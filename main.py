#!/usr/bin/env python3
"""
Voice-activated Claude assistant for Steam Deck.
Push-to-talk: Click to start, click to stop.
"""

import threading
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import tkinter as tk
from config import SAMPLE_RATE
from audio import AudioRecorder
from transcribe import get_transcriber
from claude_bridge import get_bridge


class VoiceApp:
    def __init__(self):
        self.recorder = AudioRecorder()
        self.transcriber = get_transcriber()
        self.bridge = get_bridge()
        self.is_recording = False
        self.my_window_id = None
        self.target_window_id = None

        # Create window
        self.root = tk.Tk()
        self.root.title("🎤")
        self.root.geometry("70x70+20+20")
        self.root.attributes("-topmost", True)

        # Big button
        self.btn = tk.Button(
            self.root,
            text="🎤",
            font=("Arial", 28),
            bg="#00FF00",
            activebackground="#00CC00",
            command=self.on_click
        )
        self.btn.pack(expand=True, fill="both")

        # Track window focus
        self.root.after(100, self._get_my_window_id)
        self.root.after(500, self._track_focus)

    def _get_my_window_id(self):
        try:
            result = subprocess.run(
                ["xdotool", "search", "--name", "🎤"],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0 and result.stdout.strip():
                self.my_window_id = result.stdout.strip().split('\n')[0]
        except:
            pass

    def _track_focus(self):
        try:
            result = subprocess.run(
                ["xdotool", "getactivewindow"],
                capture_output=True, text=True, timeout=1
            )
            if result.returncode == 0:
                wid = result.stdout.strip()
                if wid != self.my_window_id:
                    self.target_window_id = wid
        except:
            pass
        self.root.after(300, self._track_focus)

    def set_color(self, color):
        colors = {"green": "#00FF00", "red": "#FF0000", "yellow": "#FFFF00", "blue": "#0080FF"}
        c = colors.get(color, "#00FF00")
        # Thread-safe: schedule on main thread
        def _update():
            self.btn.config(bg=c, activebackground=c)
            self.btn.update_idletasks()
            self.root.update_idletasks()
        if threading.current_thread() is threading.main_thread():
            _update()
        else:
            self.root.after(0, _update)

    def on_click(self):
        if not self.is_recording:
            # Start recording
            self.is_recording = True
            self.bridge.last_window = self.target_window_id
            print(f"\n🎤 Recording... click again to stop")
            self.set_color("red")
            # Start recording immediately - don't delay!
            self.recorder.start()
        else:
            # Stop recording and process
            self.is_recording = False
            print("⏹️ Stopped, processing...")
            self.set_color("yellow")
            threading.Thread(target=self._process, daemon=True).start()

    def _process(self):
        audio = self.recorder.stop()

        if len(audio) < SAMPLE_RATE * 0.2:
            print("❌ Too short")
            self.set_color("green")
            return

        print(f"📝 Transcribing {len(audio)/SAMPLE_RATE:.1f}s...")

        text = self.transcriber.transcribe(audio)

        if not text or len(text.strip()) < 2:
            print("❌ Failed")
            self.set_color("green")
            return

        print(f"💬 You said: {text}")

        # Remove "Claude" from start if present
        for wake in ["claude", "claude,", "hey claude", "hey claude,", "hey cloud", "hey cloud,"]:
            if text.lower().startswith(wake):
                text = text[len(wake):].strip()
                break

        if not text:
            print("❌ Empty")
            self.set_color("green")
            return

        print(f"⌨️ Typing: {text}")
        self.set_color("blue")
        self.bridge.send_prompt(text)
        self.set_color("green")

    def run(self):
        print("=" * 50)
        print("🤖 Claude Voice Assistant (Push-to-Talk)")
        print("=" * 50)
        print("\nLoading Whisper...")
        self.transcriber.load_model()
        print("\n✅ Ready!")
        print("• Click 🎤 to START recording")
        print("• Click 🎤 again to STOP and send")
        print()
        self.root.mainloop()


if __name__ == "__main__":
    VoiceApp().run()
