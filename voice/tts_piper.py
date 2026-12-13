"""Text to speech with Piper (decision 010), behind `Synthesizer` (decision 017): the only module
that imports `piper_tts`. Runs on the CPU, in this process, with no network.

Piper downloads nothing for this voice. A Chinese voice would make it fetch a component (g2pW)
into the current folder at load time, against decision 013; such a voice needs its own pin first.
"""

from collections.abc import Iterator
from pathlib import Path

from piper_tts import PiperVoice

from voice import models


class PiperSynthesizer:
    def __init__(self, model: Path, config: Path) -> None:
        self._voice = PiperVoice.load(model, config_path=config)
        self.sample_rate: int = self._voice.config.sample_rate

    @classmethod
    def installed(cls) -> PiperSynthesizer:
        """The voice that make setup installed from its pin."""
        return cls(models.installed(*models.PIPER_VOICE), models.installed(*models.PIPER_VOICE_CONFIG))

    def synthesize(self, text: str) -> Iterator[bytes]:
        """One chunk per sentence, each made only when it is asked for."""
        for chunk in self._voice.synthesize(text):
            if chunk.sample_channels != 1 or chunk.sample_width != 2:
                raise ValueError(f"Piper gave {chunk.sample_channels} channels of {chunk.sample_width}-byte samples")
            yield chunk.audio_int16_bytes
