import json
import queue
from pathlib import Path

import sounddevice as sd
from vosk import KaldiRecognizer, Model

from config import (
    VOICE_BLOCK_SIZE,
    VOICE_CHANNELS,
    VOICE_MODEL_PATH,
    VOICE_SAMPLE_RATE,
)


class VoiceRecognition:
    def __init__(self):
        self.audio_queue = queue.Queue(maxsize=20)
        self.model = None
        self.recognizer = None
        self.stream = None
        self._running = False

    def load_model(self):
        if not Path(VOICE_MODEL_PATH).is_dir():
            raise FileNotFoundError(
                f"Offline Vosk model not found: {VOICE_MODEL_PATH}"
            )
        self.model = Model(VOICE_MODEL_PATH)
        self.recognizer = KaldiRecognizer(
            self.model,
            VOICE_SAMPLE_RATE,
        )
        self.recognizer.SetWords(False)

    def audio_callback(self, indata, frames, time_info, status):
        if status:
            print("Audio status:", status)
        try:
            self.audio_queue.put_nowait(bytes(indata))
        except queue.Full:
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                pass
            try:
                self.audio_queue.put_nowait(bytes(indata))
            except queue.Full:
                pass

    def start(self):
        if self.recognizer is None:
            self.load_model()
        try:
            self.stream = sd.RawInputStream(
                samplerate=VOICE_SAMPLE_RATE,
                channels=VOICE_CHANNELS,
                dtype="int16",
                blocksize=VOICE_BLOCK_SIZE,
                callback=self.audio_callback,
            )
            self.stream.start()
            self._running = True
        except sd.PortAudioError as error:
            raise RuntimeError(
                f"Unable to open microphone at {VOICE_SAMPLE_RATE} Hz: {error}"
            ) from error

    def get_audio_result(self):
        try:
            data = self.audio_queue.get(timeout=0.1)
        except queue.Empty:
            return ""

        if self.recognizer.AcceptWaveform(data):
            result = json.loads(
                self.recognizer.Result()
            )
            return result.get("text", "").strip()

        return ""

    def stop(self):
        self._running = False
        if self.stream is not None:
            try:
                if self.stream.active:
                    self.stream.stop()
            finally:
                try:
                    self.stream.close()
                finally:
                    self.stream = None
                self.stream = None
