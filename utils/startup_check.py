import importlib
from pathlib import Path

from config import VOICE_MODEL_PATH


REQUIRED_MODULES = [
    "cv2",
    "mediapipe",
    "numpy",
    "PySide6",
    "pyautogui",
]


def run_startup_checks():
    errors = []

    for module_name in REQUIRED_MODULES:
        try:
            importlib.import_module(module_name)
        except Exception as exc:
            errors.append(
                f"Could not load {module_name}: {exc}"
            )

    model_path = Path(VOICE_MODEL_PATH)
    # The voice model is optional for camera and dashboard startup.  The voice
    # worker reports a precise error if voice recognition is requested.
    if not model_path.is_dir():
        return errors

    return errors
