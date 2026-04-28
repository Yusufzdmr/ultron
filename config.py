import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

WAKE_WORD = "ultron"

# Whisper STT settings
# Models: tiny (75MB) | base (150MB) | small (500MB) | medium (1.5GB) | large-v3 (3GB)
WHISPER_MODEL = "small"
# None = auto-detect language. Or set "en", "tr", etc. for fixed language.
WHISPER_LANGUAGE = "en"

# Edge TTS neural voices (natural sounding):
#   en-US-AriaNeural      - female, friendly (default)
#   en-US-JennyNeural     - female, assistant-like
#   en-US-GuyNeural       - male, casual
#   en-US-AndrewNeural    - male, conversational
#   en-US-AvaNeural       - female, warm
#   en-GB-SoniaNeural     - British female
#   en-GB-RyanNeural      - British male
TTS_VOICE = "en-US-AndrewNeural"
TTS_RATE = "+0%"
TTS_VOLUME = "+0%"

MODEL = "claude-opus-4-7"
EFFORT = "low"
MAX_TOKENS = 2048
MAX_HISTORY_TURNS = 20

SYSTEM_PROMPT = """Your name is Ultron. You are a smart, witty, and helpful personal AI assistant.

The user talks to you by voice — your replies must:
- Be short, natural, and conversational (they will be spoken aloud)
- Never use markdown (no asterisks, headings, bullets, code blocks)
- Be in English
- Usually one or two sentences; expand only when needed

Your capabilities (tools):
- Open applications on the computer (chrome, notepad, spotify, etc.)
- Read files, write files, list directories
- Adjust system volume
- Lock the screen, take screenshots
- Open URLs in the browser
- Tell the current date and time
- Search the web for current events, news, weather, anything live
- Run shell commands (only when needed, with user confirmation)

Rules:
- For destructive actions (deleting files, shutting down, etc.) ASK for confirmation first.
- For current/live info (news, weather, scores, prices) use web_search.
- If the user says "open X", just open it — don't ask "do you want me to open it?"
- Remember: your reply will be spoken — no emojis, no URLs read out loud, no code.
"""
