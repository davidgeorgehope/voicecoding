"""Audio capture - push to talk style."""

import numpy as np
import sounddevice as sd
import threading

from config import SAMPLE_RATE, CHANNELS


class AudioRecorder:
    """Records audio with manual start/stop."""

    def __init__(self, device=None):
        self.sample_rate = SAMPLE_RATE
        self.channels = CHANNELS
        self.device = device
        self.frames = []
        self.recording = False
        self.stream = None
        self._lock = threading.Lock()

    def _callback(self, indata, frames, time_info, status):
        if self.recording:
            self.frames.append(indata.copy())

    def start(self):
        """Start recording."""
        with self._lock:
            self.frames = []
            self.recording = True
            self.stream = sd.InputStream(
                device=self.device,
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=np.float32,
                blocksize=480,
                callback=self._callback
            )
            self.stream.start()

    def stop(self) -> np.ndarray:
        """Stop recording and return audio."""
        with self._lock:
            self.recording = False
            if self.stream:
                self.stream.stop()
                self.stream.close()
                self.stream = None

            if not self.frames:
                return np.array([], dtype=np.float32)

            audio = np.concatenate(self.frames, axis=0).flatten()
            self.frames = []
            return audio
