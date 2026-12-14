"""Where the speech models are: mise installs each from its pin in mise.toml (decision 013), and
`mise where` names the folder. Standard library only."""

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Whisper base.en, CTranslate2 format: four files, each its own pin, that faster-whisper reads
# from one folder.
WHISPER_FILES = (
    ("http:whisper-base-en-model", "model.bin"),
    ("http:whisper-base-en-config", "config.json"),
    ("http:whisper-base-en-tokenizer", "tokenizer.json"),
    ("http:whisper-base-en-vocabulary", "vocabulary.txt"),
)
PIPER_VOICE = ("http:piper-lessac-medium", "en_US-lessac-medium.onnx")
PIPER_VOICE_CONFIG = ("http:piper-lessac-medium-config", "en_US-lessac-medium.onnx.json")


class ModelMissing(RuntimeError):
    """A model that isn't installed; the message says how to install it."""


def installed(tool: str, filename: str) -> Path:
    mise = shutil.which("mise")
    if mise is None:
        raise ModelMissing("mise isn't on PATH; the speech models are installed by make setup")
    found = subprocess.run([mise, "where", tool], cwd=ROOT, capture_output=True, text=True, check=False)
    path = Path(found.stdout.strip()) / filename
    if found.returncode != 0 or not path.is_file():
        raise ModelMissing(f"{tool} isn't installed: run make setup")
    return path


def missing() -> list[str]:
    """The model pins that aren't installed, so start can refuse before it launches the agent."""
    absent = []
    for tool, filename in (*WHISPER_FILES, PIPER_VOICE, PIPER_VOICE_CONFIG):
        try:
            installed(tool, filename)
        except ModelMissing:
            absent.append(tool)
    return absent
