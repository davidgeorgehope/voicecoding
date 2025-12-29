"""Configuration settings for the voice assistant."""

from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
SOUNDS_DIR = ASSETS_DIR / "sounds"

# Audio settings
SAMPLE_RATE = 16000  # Required by Whisper and most wake word models
CHANNELS = 1
CHUNK_SIZE = 512  # Samples per chunk for processing
RECORD_SECONDS_MAX = 30  # Maximum recording length

# Voice Activity Detection
VAD_AGGRESSIVENESS = 2  # 0-3, higher = more aggressive filtering
SILENCE_THRESHOLD_SEC = 1.5  # Seconds of silence to stop recording
MIN_SPEECH_SEC = 0.5  # Minimum speech duration to process

# Whisper settings
WHISPER_MODEL = "base"  # Options: tiny, base, small, medium, large
WHISPER_LANGUAGE = "en"  # Set to None for auto-detect

# Wake word settings
WAKE_WORD = "claude"
WAKE_WORD_THRESHOLD = 0.5  # Confidence threshold (0-1)

# Hotkey settings (modifier + key)
HOTKEY_MODIFIER = "<super>"
HOTKEY_KEY = "<shift>+c"  # Super+Shift+C

# Claude Code settings
CLAUDE_CMD = "claude"  # Command to invoke Claude Code CLI
USE_NEW_TERMINAL = True  # Open Claude in a new terminal window
TERMINAL_CMD = "konsole"  # KDE terminal (default on Steam Deck desktop mode)

# UI settings
TRAY_ICON_SIZE = (64, 64)

# Sound feedback
SOUND_ENABLED = True
