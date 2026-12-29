"""Text to speech with Piper (decision 010), behind `Synthesizer` (decision 017): the only module
that imports `piper_tts`. Runs on the CPU, in this process, with no network.

Piper downloads nothing for this voice. A Chinese voice would make it fetch a component (g2pW)
into the current folder at load time, against decision 013; such a voice needs its own pin first.
"""

from collections.abc import Iterator
from pathlib import Path

from piper_tts import PiperVoice, SynthesisConfig

from voice import models


class _Voice(PiperVoice):
    """Piper, with a space before each sentence's sounds. It makes each sentence on its own, and without
    the space it can drop the first sound: "Spread the butter" was heard as "bread the butter"."""

    @classmethod
    def read(cls, model: Path, config: Path) -> _Voice:
        voice = PiperVoice.load(model, config_path=config)  # always a plain PiperVoice
        return cls(voice.session, voice.config, espeak_data_dir=voice.espeak_data_dir, download_dir=voice.download_dir)

    def phonemize(self, text: str) -> list[list[str]]:
        return [[" ", *sentence] for sentence in super().phonemize(text) if sentence]


class PiperSynthesizer:
    def __init__(self, model: Path, config: Path, *, steady: bool = False) -> None:
        """`steady` turns off Piper's random variation, so the same text is the same audio every
        time: for the speech tests say (decision 012), never the agent's own voice."""
        self._voice = _Voice.read(model, config)
        self.sample_rate: int = self._voice.config.sample_rate
        self._config = SynthesisConfig(noise_scale=0.0, noise_w_scale=0.0) if steady else None

    @classmethod
    def installed(cls, *, steady: bool = False) -> PiperSynthesizer:
        """The voice that make setup installed from its pin."""
        return cls(models.installed(*models.PIPER_VOICE), models.installed(*models.PIPER_VOICE_CONFIG), steady=steady)

    def synthesize(self, text: str) -> Iterator[bytes]:
        """One chunk per sentence, each made only when it is asked for."""
        for chunk in self._voice.synthesize(text, syn_config=self._config):
            if chunk.sample_channels != 1 or chunk.sample_width != 2:
                raise ValueError(f"Piper gave {chunk.sample_channels} channels of {chunk.sample_width}-byte samples")
            yield chunk.audio_int16_bytes
