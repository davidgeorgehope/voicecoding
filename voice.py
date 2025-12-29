#!/usr/bin/env python3
"""
Simple voice-to-Claude assistant.
Press Enter to record, speak, then it sends to Claude.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from audio import AudioRecorder
from transcribe import get_transcriber
from claude_bridge import get_bridge
from config import SAMPLE_RATE


def main():
    print("=" * 50)
    print("🤖 Claude Voice Assistant")
    print("=" * 50)
    print()

    print("Loading Whisper model...")
    transcriber = get_transcriber()
    transcriber.load_model()

    recorder = AudioRecorder()
    bridge = get_bridge()

    print()
    print("✅ Ready!")
    print()

    while True:
        try:
            input("Press ENTER to record (Ctrl+C to quit)...")
        except KeyboardInterrupt:
            print("\n👋 Bye!")
            break

        print("\n🎤 Recording... speak now! (stops on silence)")

        audio = recorder.record_until_silence(
            callback=lambda s: print(f"  [{s}]")
        )

        if len(audio) < SAMPLE_RATE * 0.3:
            print("❌ No speech detected\n")
            continue

        print(f"📝 Transcribing {len(audio)/SAMPLE_RATE:.1f}s...")

        text = transcriber.transcribe(audio)

        if not text or len(text.strip()) < 2:
            print("❌ Could not transcribe\n")
            continue

        print(f"💬 You said: {text}")

        # Remove wake word if present
        text_lower = text.lower()
        for wake in ["claude", "claude,", "hey claude", "hey claude,"]:
            if text_lower.startswith(wake):
                text = text[len(wake):].strip()
                break

        if not text:
            print("❌ Empty command\n")
            continue

        print(f"🚀 Sending: {text}\n")
        bridge.send_prompt(text)
        print()


if __name__ == "__main__":
    main()
