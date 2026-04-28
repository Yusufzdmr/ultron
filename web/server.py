import asyncio
import threading
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import config
from brain.ultron import Ultron
from voice.listener import Listener
from voice.speaker import Speaker
from web.event_bus import EventBus

bus = EventBus()
state: dict = {
    "voice": config.TTS_VOICE,
    "running": False,
    "speaker": None,
}

EXIT_PHRASES = ("shut down", "shutdown", "goodbye", "bye ultron", "exit", "quit", "stop listening")


def is_exit(text: str) -> bool:
    lower = text.lower()
    return any(p in lower for p in EXIT_PHRASES)


def voice_loop():
    speaker = Speaker(
        voice=state["voice"],
        rate=config.TTS_RATE,
        volume=config.TTS_VOLUME,
        bus=bus,
    )
    state["speaker"] = speaker
    listener = Listener(
        wake_word=config.WAKE_WORD,
        whisper_model=config.WHISPER_MODEL,
        language=config.WHISPER_LANGUAGE,
        bus=bus,
    )
    ultron = Ultron(
        api_key=config.ANTHROPIC_API_KEY,
        model=config.MODEL,
        system_prompt=config.SYSTEM_PROMPT,
        effort=config.EFFORT,
        max_tokens=config.MAX_TOKENS,
        max_history_turns=config.MAX_HISTORY_TURNS,
        bus=bus,
    )
    state["ultron"] = ultron

    bus.emit("state", state="idle")
    speaker.say("Hey boss, what do you need?")

    while True:
        try:
            command = listener.listen_for_wake_word()

            if not command:
                speaker.say("Yes?")
                command = listener.listen_for_command()
                if not command:
                    speaker.say("I didn't catch that.")
                    continue

            bus.emit("transcript", role="user", text=command)

            if is_exit(command):
                speaker.say("Goodbye.")
                break

            response = ultron.ask(command)
            bus.emit("transcript", role="assistant", text=response)
            speaker.say(response)

            while True:
                followup = listener.listen_for_command(timeout=None)
                if not followup:
                    continue
                bus.emit("transcript", role="user", text=followup)
                if is_exit(followup):
                    speaker.say("Goodbye.")
                    return
                response = ultron.ask(followup)
                bus.emit("transcript", role="assistant", text=response)
                speaker.say(response)

        except Exception as e:
            print(f"[VoiceLoop] error: {e}")
            bus.emit("error", message=str(e))


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not config.ANTHROPIC_API_KEY:
        print("[Server] WARNING: ANTHROPIC_API_KEY not set, voice loop disabled.")
    elif not state["running"]:
        state["running"] = True
        thread = threading.Thread(target=voice_loop, daemon=True)
        thread.start()
    yield


app = FastAPI(lifespan=lifespan)

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def index():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/voices")
async def voices():
    return {
        "current": state["voice"],
        "options": [
            {"id": "en-US-AndrewNeural", "label": "Andrew (US, conversational male)"},
            {"id": "en-US-AriaNeural", "label": "Aria (US, friendly female)"},
            {"id": "en-US-JennyNeural", "label": "Jenny (US, assistant female)"},
            {"id": "en-US-AvaNeural", "label": "Ava (US, warm female)"},
            {"id": "en-US-GuyNeural", "label": "Guy (US, casual male)"},
            {"id": "en-US-DavisNeural", "label": "Davis (US, male)"},
            {"id": "en-US-EmmaNeural", "label": "Emma (US, conversational female)"},
            {"id": "en-GB-RyanNeural", "label": "Ryan (UK male)"},
            {"id": "en-GB-SoniaNeural", "label": "Sonia (UK female)"},
            {"id": "en-AU-NatashaNeural", "label": "Natasha (AU female)"},
            {"id": "en-IN-NeerjaNeural", "label": "Neerja (IN female)"},
        ],
    }


@app.post("/api/voice/{voice}")
async def set_voice(voice: str):
    state["voice"] = voice
    if state["speaker"]:
        state["speaker"].voice = voice
    bus.emit("voice_changed", voice=voice)
    return {"ok": True, "voice": voice}


@app.post("/api/say")
async def say(payload: dict):
    text = payload.get("text", "").strip()
    if text and state["speaker"]:
        state["speaker"].say(text)
    return {"ok": True}


@app.get("/api/status")
async def status():
    return {
        "running": state["running"],
        "voice": state["voice"],
        "model": config.MODEL,
        "whisper_model": config.WHISPER_MODEL,
    }


@app.websocket("/ws")
async def ws(websocket: WebSocket):
    await websocket.accept()
    q = bus.subscribe()
    loop = asyncio.get_event_loop()
    try:
        while True:
            event = await loop.run_in_executor(None, q.get)
            await websocket.send_json(event)
    except WebSocketDisconnect:
        pass
    finally:
        bus.unsubscribe(q)
