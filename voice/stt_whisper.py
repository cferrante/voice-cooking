"""Speech to text with faster-whisper (decision 010), behind `Transcriber` (decision 017): the
only module that imports `faster_whisper`. Runs on the CPU, in this process, with no network.

faster-whisper reads a model from one folder, and would download a missing tokenizer, so the
four pinned files are linked into a temporary folder for the load, with local files only.
"""

import tempfile
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

from voice import models
from voice.wire import SAMPLE_RATE

if SAMPLE_RATE != 16_000:  # Whisper hears 16 kHz only; the page sends SAMPLE_RATE
    raise ImportError(f"the wire sample rate {SAMPLE_RATE} isn't the 16000 Hz Whisper hears")

NO_SPEECH = 0.6  # a segment Whisper itself rates more likely silence than speech is dropped


class WhisperTranscriber:
    def __init__(self, files: dict[str, Path]) -> None:
        with tempfile.TemporaryDirectory(prefix="whisper-") as folder:
            for name, path in files.items():
                (Path(folder) / name).symlink_to(path)
            self._model = WhisperModel(folder, device="cpu", compute_type="int8", local_files_only=True)

    @classmethod
    def installed(cls) -> WhisperTranscriber:
        """The model that make setup installed from its pins."""
        return cls({name: models.installed(tool, name) for tool, name in models.WHISPER_FILES})

    def _hint(self, names: Sequence[str]) -> str:
        """The names as one hint, with whole names left out once it is full: faster-whisper would cut
        it in the middle of one, and say nothing."""
        most = self._model.max_length // 2 - 1  # tokens, as faster-whisper counts them
        hint = ""
        for name in names:
            longer = f"{hint}, {name}" if hint else name
            if len(self._model.hf_tokenizer.encode(f" {longer}", add_special_tokens=False).ids) <= most:
                hint = longer
        return hint

    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        audio = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
        segments, _ = self._model.transcribe(
            audio,
            language="en",
            beam_size=5,
            condition_on_previous_text=False,
            without_timestamps=True,
            hotwords=self._hint(names) or None,
        )
        return " ".join(s.text.strip() for s in segments if s.no_speech_prob < NO_SPEECH).strip()
