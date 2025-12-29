"""Bridge to type into Claude Code session using xdotool."""

import subprocess
import time


class ClaudeBridge:
    """Types transcribed text into the previously focused window."""

    def __init__(self):
        self.last_window = None

    def remember_window(self):
        """Remember the currently focused window (call before mic button clicked)."""
        try:
            result = subprocess.run(
                ["xdotool", "getactivewindow"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.returncode == 0:
                self.last_window = result.stdout.strip()
                print(f"Remembered window: {self.last_window}")
        except Exception as e:
            print(f"Could not get active window: {e}")

    def send_prompt(self, text: str) -> bool:
        """Type text into the previously focused window."""
        if not self.last_window:
            print("No window remembered, typing into active window")

        try:
            # Small delay to ensure we're ready
            time.sleep(0.1)

            # Focus the remembered window (or just use current if none)
            if self.last_window:
                subprocess.run(
                    ["xdotool", "windowactivate", "--sync", self.last_window],
                    timeout=2
                )
                time.sleep(0.1)

            # Type the text
            subprocess.run(
                ["xdotool", "type", "--delay", "10", text],
                timeout=30
            )

            # Press Enter to send
            time.sleep(0.05)
            subprocess.run(["xdotool", "key", "Return"], timeout=2)

            print("Typed into Claude!")
            return True

        except Exception as e:
            print(f"Error typing: {e}")
            return False


_bridge = None


def get_bridge() -> ClaudeBridge:
    global _bridge
    if _bridge is None:
        _bridge = ClaudeBridge()
    return _bridge
