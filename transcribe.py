"""Speech-to-text transcription using Whisper."""

import numpy as np
import whisper
import warnings

from config import WHISPER_MODEL, WHISPER_LANGUAGE, SAMPLE_RATE

# Suppress FP16 warning on CPU
warnings.filterwarnings("ignore", message="FP16 is not supported on CPU")


class Transcriber:
    """Transcribes audio using OpenAI Whisper."""

    def __init__(self, model_name: str = None):
        """
        Initialize the transcriber.

        Args:
            model_name: Whisper model to use (tiny, base, small, medium, large)
        """
        self.model_name = model_name or WHISPER_MODEL
        self.model = None
        self._loaded = False

    def load_model(self):
        """Load the Whisper model. Call this on startup."""
        if not self._loaded:
            print(f"Loading Whisper model '{self.model_name}'...")
            self.model = whisper.load_model(self.model_name)
            self._loaded = True
            print("Whisper model loaded.")

    # Common Whisper hallucinations on silence/noise
    HALLUCINATIONS = {
        "you", "you.", "you!", "you?",
        "thank you", "thank you.", "thanks", "thanks.",
        "thank you for watching", "thank you for watching.",
        "thanks for watching", "thanks for watching.",
        "bye", "bye.", "goodbye", "goodbye.",
        "see you", "see you.", "see you next time",
        "subscribe", "like and subscribe",
        "...", ".", "",
    }

    def transcribe(self, audio: np.ndarray) -> str:
        """
        Transcribe audio to text.

        Args:
            audio: numpy array of audio samples (float32, 16kHz)

        Returns:
            Transcribed text string
        """
        if not self._loaded:
            self.load_model()

        if len(audio) == 0:
            return ""

        # Ensure audio is float32 and normalized
        audio = audio.astype(np.float32)

        # Check audio levels - reject if too quiet (likely silence)
        max_val = np.abs(audio).max()
        mean_val = np.abs(audio).mean()

        if max_val < 0.005:
            print(f"⚠️ Audio too quiet (max={max_val:.4f}) - no speech detected")
            return ""

        if mean_val < 0.0001:
            print(f"⚠️ Audio mostly silence (mean={mean_val:.6f})")
            return ""

        # Normalize audio levels
        if max_val > 1.0:
            # int16 format, convert to float range
            audio = audio / 32768.0
            max_val = np.abs(audio).max()

        # Boost quiet audio for better recognition
        if max_val < 0.5:
            audio = audio / max_val * 0.7

        # Don't pad short audio - it causes hallucinations on the silence
        # Whisper can handle variable length input fine

        # Transcribe
        options = {
            "language": WHISPER_LANGUAGE,
            "fp16": False,  # CPU doesn't support FP16
        }

        result = self.model.transcribe(audio, **options)
        text = result["text"].strip()

        # Filter out common hallucinations
        if text.lower() in self.HALLUCINATIONS:
            print(f"⚠️ Filtered hallucination: '{text}'")
            return ""

        return text

    def transcribe_file(self, audio_path: str) -> str:
        """
        Transcribe audio from a file.

        Args:
            audio_path: Path to audio file

        Returns:
            Transcribed text string
        """
        if not self._loaded:
            self.load_model()

        result = self.model.transcribe(
            audio_path,
            language=WHISPER_LANGUAGE,
            fp16=False,
        )

        return result["text"].strip()


# Global instance for reuse
_transcriber = None


def get_transcriber() -> Transcriber:
    """Get the global transcriber instance."""
    global _transcriber
    if _transcriber is None:
        _transcriber = Transcriber()
    return _transcriber


if __name__ == "__main__":
    # Test with microphone
    from audio import AudioRecorder

    print("Testing transcription...")
    print("Speak now!")

    recorder = AudioRecorder()
    transcriber = get_transcriber()
    transcriber.load_model()

    audio = recorder.record_until_silence(callback=lambda s: print(f"Status: {s}"))

    if len(audio) > 0:
        print("Transcribing...")
        text = transcriber.transcribe(audio)
        print(f"Transcription: {text}")
    else:
        print("No audio recorded")
