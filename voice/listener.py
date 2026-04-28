import io
import wave

import numpy as np
import speech_recognition as sr
from faster_whisper import WhisperModel


class Listener:
    def __init__(
        self,
        wake_word: str = "ultron",
        whisper_model: str = "base",
        language: str | None = None,
        bus=None,
    ):
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.4
        self.recognizer.non_speaking_duration = 0.2
        self.recognizer.dynamic_energy_threshold = False
        self.recognizer.energy_threshold = 200
        self.microphone = sr.Microphone(sample_rate=16000)
        self.wake_word = wake_word.lower()
        self.language = language
        self.bus = bus

        self._emit("status", message=f"Loading Whisper model '{whisper_model}'...")
        print(f"[Listener] Loading Whisper model '{whisper_model}'...")
        self.model = WhisperModel(whisper_model, device="cpu", compute_type="int8")

        self._emit("status", message="Calibrating ambient noise...")
        print("[Listener] Calibrating ambient noise...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1.5)
        self._emit("status", message="Ready")
        print("[Listener] Ready.")

    def _emit(self, event_type: str, **data):
        if self.bus is not None:
            self.bus.emit(event_type, **data)

    def _audio_to_numpy(self, audio_data: sr.AudioData) -> np.ndarray:
        wav_bytes = audio_data.get_wav_data(convert_rate=16000, convert_width=2)
        with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
            samples = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
        return samples.astype(np.float32) / 32768.0

    def _recognize(self, audio: sr.AudioData) -> str | None:
        audio_np = self._audio_to_numpy(audio)
        try:
            segments, _ = self.model.transcribe(
                audio_np,
                beam_size=1,
                best_of=1,
                language=self.language,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 200},
                condition_on_previous_text=False,
            )
            text = " ".join(seg.text for seg in segments).strip()
            return text or None
        except Exception as e:
            print(f"[Listener] Whisper error: {e}")
            return None

    def listen_for_wake_word(self) -> str:
        self._emit("state", state="listening_wake")
        with self.microphone as source:
            while True:
                try:
                    audio = self.recognizer.listen(source, timeout=None, phrase_time_limit=8)
                except sr.WaitTimeoutError:
                    continue
                text = self._recognize(audio)
                if text is None:
                    continue
                print(f"[Heard] {text}")
                self._emit("heard", text=text)
                lower = text.lower()
                if self.wake_word in lower:
                    idx = lower.find(self.wake_word)
                    after = text[idx + len(self.wake_word):].strip(" ,.!?")
                    return after

    def listen_for_command(
        self, timeout: int | None = None, phrase_time_limit: int = 15
    ) -> str | None:
        self._emit("state", state="listening_command")
        with self.microphone as source:
            try:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit,
                )
            except sr.WaitTimeoutError:
                return None
        text = self._recognize(audio)
        if text:
            print(f"[Command] {text}")
        return text
