"""Stand-ins for the speech interfaces, for tests with no model. Each meets the same contract
as the adapter it stands in for (tests/test_voice_contracts.py)."""

from collections.abc import Iterator, Sequence

STAND_IN_RATE = 16_000
SECONDS_PER_CHARACTER = 0.06  # about the pace of a recorded voice


class StandInSynthesizer:
    """Speaks each sentence as silence, as long as a voice would take to say it."""

    sample_rate = STAND_IN_RATE

    def synthesize(self, text: str) -> Iterator[bytes]:
        for sentence in (s for s in text.split(". ") if s.strip()):
            samples = round(len(sentence) * SECONDS_PER_CHARACTER * self.sample_rate)
            yield b"\x00\x00" * samples


class StandInTranscriber:
    """Hears `text` in any audio that isn't silent, and nothing in silence."""

    def __init__(self, text: str = "next") -> None:
        self.text = text
        self.names: Sequence[str] = ()  # the last ones it was told to expect

    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        self.names = names
        return self.text if pcm.strip(b"\x00") else ""
