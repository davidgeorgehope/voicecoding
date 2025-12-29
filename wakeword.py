"""Wake word detection using OpenWakeWord."""

import numpy as np
from openwakeword.model import Model as OWWModel
import threading
import queue

from config import WAKE_WORD_THRESHOLD, SAMPLE_RATE, CHUNK_SIZE


class WakeWordDetector:
    """Detects the 'Claude' wake word using OpenWakeWord."""

    def __init__(self, threshold: float = None):
        """
        Initialize the wake word detector.

        Args:
            threshold: Detection confidence threshold (0-1)
        """
        self.threshold = threshold or WAKE_WORD_THRESHOLD
        self.model = None
        self._loaded = False
        self._listening = False
        self._audio_queue = queue.Queue()

    def load_model(self):
        """Load the OpenWakeWord model."""
        if not self._loaded:
            print("Loading wake word model...")
            # OpenWakeWord uses pre-trained models
            # The 'hey_jarvis' model is similar phonetically and works as fallback
            # For "Claude", we can use a custom model or the built-in ones
            self.model = OWWModel(
                wakeword_models=["hey_jarvis"],  # Built-in model as base
                inference_framework="onnx"
            )
            self._loaded = True
            print("Wake word model loaded.")

    def detect(self, audio_chunk: np.ndarray) -> bool:
        """
        Check if wake word is detected in audio chunk.

        Args:
            audio_chunk: numpy array of audio samples (float32, 16kHz)

        Returns:
            True if wake word detected, False otherwise
        """
        if not self._loaded:
            self.load_model()

        # Convert to int16 for OpenWakeWord
        if audio_chunk.dtype == np.float32:
            audio_chunk = (audio_chunk * 32767).astype(np.int16)

        # Get prediction
        prediction = self.model.predict(audio_chunk)

        # Check all wake word models
        for name, scores in self.model.prediction_buffer.items():
            if len(scores) > 0 and scores[-1] > self.threshold:
                return True

        return False

    def reset(self):
        """Reset the detection buffer."""
        if self.model:
            self.model.reset()


class SimpleWakeWordDetector:
    """
    Simplified wake word detector that uses Whisper for detection.

    This is more accurate for "Claude" since we can match the exact word,
    but uses more resources. Good for Steam Deck which has decent CPU.
    """

    def __init__(self):
        self.buffer = []
        self.buffer_duration = 2.0  # seconds
        self.buffer_samples = int(SAMPLE_RATE * self.buffer_duration)
        self._transcriber = None

    def add_audio(self, audio_chunk: np.ndarray):
        """Add audio chunk to the rolling buffer."""
        self.buffer.extend(audio_chunk.tolist())
        # Keep only recent audio
        if len(self.buffer) > self.buffer_samples:
            self.buffer = self.buffer[-self.buffer_samples:]

    def check_wake_word(self) -> bool:
        """
        Check if 'Claude' was said in recent audio.

        Returns:
            True if wake word detected
        """
        if len(self.buffer) < SAMPLE_RATE:  # Need at least 1 second
            return False

        if self._transcriber is None:
            from transcribe import Transcriber
            # Use tiny model for wake word - faster
            self._transcriber = Transcriber("tiny")
            self._transcriber.load_model()

        # Transcribe the buffer
        audio = np.array(self.buffer, dtype=np.float32)
        text = self._transcriber.transcribe(audio).lower()

        # Check for wake word
        wake_words = ["claude", "cloud", "claud", "klaud"]  # Common mishearings
        for word in wake_words:
            if word in text:
                self.buffer = []  # Clear buffer after detection
                return True

        return False

    def reset(self):
        """Clear the audio buffer."""
        self.buffer = []


if __name__ == "__main__":
    import sounddevice as sd

    print("Testing wake word detection...")
    print("Say 'Claude' to test detection")

    detector = SimpleWakeWordDetector()

    def audio_callback(indata, frames, time_info, status):
        detector.add_audio(indata.flatten())

    check_interval = 0
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype=np.float32,
        blocksize=CHUNK_SIZE,
        callback=audio_callback
    ):
        print("Listening...")
        while True:
            import time
            time.sleep(0.5)
            check_interval += 1

            # Check every 2 seconds
            if check_interval >= 4:
                check_interval = 0
                if detector.check_wake_word():
                    print("Wake word detected!")
                    break

    print("Done!")
