from PySide6.QtCore import QThread, Signal

from core.voice_recognition import VoiceRecognition


class VoiceWorker(QThread):
    transcript_ready = Signal(str)
    error_occurred = Signal(str)
    listening_changed = Signal(bool)

    def __init__(self):
        super().__init__()
        self.recognizer = None

    def run(self):
        try:
            self.recognizer = VoiceRecognition()
            self.recognizer.load_model()
            self.recognizer.start()
            self.listening_changed.emit(True)

            while not self.isInterruptionRequested():
                text = self.recognizer.get_audio_result()
                if text:
                    self.transcript_ready.emit(text)
        except Exception as error:
            self.error_occurred.emit(str(error))
        finally:
            if self.recognizer:
                self.recognizer.stop()
            self.listening_changed.emit(False)

    def stop(self):
        self.requestInterruption()
        self.wait()
