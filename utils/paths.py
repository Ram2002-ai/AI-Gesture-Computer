import sys
from pathlib import Path


def get_base_path():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[1]


def get_model_path():
    return get_base_path() / "models" / "vosk-model-small-en-us-0.15"


def get_resource_path(*parts):
    return get_base_path().joinpath(*parts)
