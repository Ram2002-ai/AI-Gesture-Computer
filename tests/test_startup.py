from pathlib import Path

from config import VOICE_MODEL_PATH
from utils.startup_check import run_startup_checks


def test_voice_model_directory_exists():
    assert Path(VOICE_MODEL_PATH).is_dir()


def test_startup_checks_pass():
    errors = run_startup_checks()
    assert errors == [], "\n".join(errors)
