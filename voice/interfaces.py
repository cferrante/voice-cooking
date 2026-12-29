"""The speech interfaces this repo defines (decision 017): each speech library sits behind one,
in its own adapter module, so it can be replaced without touching the rest of the agent.

Audio is 16-bit little-endian mono PCM. A transcriber hears it at `voice.wire.SAMPLE_RATE`; a
synthesizer speaks at its own `sample_rate`, and the pipeline resamples for the page.
"""

from collections.abc import Iterator, Sequence
from typing import Protocol, runtime_checkable


@runtime_checkable
class Transcriber(Protocol):
    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        """What was said in one utterance; an empty string if nothing was. `names` are words to expect,
        as a hint only: they aren't heard unless said."""
        ...


@runtime_checkable
class Synthesizer(Protocol):
    sample_rate: int

    def synthesize(self, text: str) -> Iterator[bytes]:
        """The text spoken, in chunks as they are ready, so the first can play before the last
        is made."""
        ...
