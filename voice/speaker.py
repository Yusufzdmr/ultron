import asyncio
import os
import tempfile
import threading

import edge_tts
import pygame


class Speaker:
    def __init__(
        self,
        voice: str = "en-US-AndrewNeural",
        rate: str = "+0%",
        volume: str = "+0%",
        bus=None,
    ):
        self.voice = voice
        self.rate = rate
        self.volume = volume
        self.bus = bus
        self._lock = threading.Lock()
        pygame.mixer.init(frequency=24000)

    def _emit(self, event_type: str, **data):
        if self.bus is not None:
            self.bus.emit(event_type, **data)

    def say(self, text: str):
        if not text:
            return
        with self._lock:
            print(f"[Ultron] {text}")
            self._emit("state", state="speaking")
            try:
                asyncio.run(self._speak(text))
            except Exception as e:
                print(f"[Speaker] TTS hatası: {e}")
            self._emit("state", state="idle")

    async def _speak(self, text: str):
        fd, tmp_path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        try:
            communicate = edge_tts.Communicate(
                text, self.voice, rate=self.rate, volume=self.volume
            )
            await communicate.save(tmp_path)

            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.05)
            pygame.mixer.music.unload()
        finally:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
