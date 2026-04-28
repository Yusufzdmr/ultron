import sys

import config
from brain.ultron import Ultron
from voice.listener import Listener
from voice.speaker import Speaker

EXIT_PHRASES = ("shut down", "shutdown", "goodbye", "bye ultron", "exit", "quit", "stop listening")


def is_exit(text: str) -> bool:
    lower = text.lower()
    return any(phrase in lower for phrase in EXIT_PHRASES)


def main():
    if not config.ANTHROPIC_API_KEY:
        print("ERROR: ANTHROPIC_API_KEY is not set.")
        print("Create a '.env' file with ANTHROPIC_API_KEY=...")
        sys.exit(1)

    speaker = Speaker(
        voice=config.TTS_VOICE,
        rate=config.TTS_RATE,
        volume=config.TTS_VOLUME,
    )
    listener = Listener(
        wake_word=config.WAKE_WORD,
        whisper_model=config.WHISPER_MODEL,
        language=config.WHISPER_LANGUAGE,
    )
    ultron = Ultron(
        api_key=config.ANTHROPIC_API_KEY,
        model=config.MODEL,
        system_prompt=config.SYSTEM_PROMPT,
        effort=config.EFFORT,
        max_tokens=config.MAX_TOKENS,
        max_history_turns=config.MAX_HISTORY_TURNS,
    )

    speaker.say("Hey boss, what do you need?")

    while True:
        try:
            print(f"\n[Waiting] Listening for '{config.WAKE_WORD}'...")
            command = listener.listen_for_wake_word()

            if not command:
                speaker.say("Yes?")
                command = listener.listen_for_command()
                if not command:
                    speaker.say("I didn't catch that.")
                    continue

            if is_exit(command):
                speaker.say("Goodbye.")
                break

            response = ultron.ask(command)
            speaker.say(response)

            # Conversation mode: listen for follow-ups without wake word.
            # No timeout — waits indefinitely until you speak or quit.
            while True:
                print("[Conversation] Listening...")
                followup = listener.listen_for_command(timeout=None)
                if not followup:
                    continue
                if is_exit(followup):
                    speaker.say("Goodbye.")
                    return
                response = ultron.ask(followup)
                speaker.say(response)

        except KeyboardInterrupt:
            speaker.say("Goodbye.")
            break
        except Exception as e:
            print(f"[Error] {e}")
            speaker.say("Something went wrong, try again.")


if __name__ == "__main__":
    main()
