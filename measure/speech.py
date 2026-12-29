"""Test speech made when the tests run, never recorded (decision 012): a `Synthesizer`'s audio,
resampled to the rate a `Transcriber` hears and padded with silence, as a cook's pause would."""

from array import array

from voice.interfaces import Synthesizer
from voice.wire import SAMPLE_RATE

PAUSE_S = 0.3


def resample(pcm: bytes, rate: int, to: int = SAMPLE_RATE) -> bytes:
    """16-bit PCM from `rate` to `to` by linear interpolation: enough for test speech."""
    src = array("h", pcm)
    if rate == to or not src:
        return pcm
    n = len(src) * to // rate
    out = array("h", bytes(2 * n))
    for i in range(n):
        x = i * rate / to
        j = int(x)
        b = src[j + 1] if j + 1 < len(src) else src[j]
        out[i] = round(src[j] + (b - src[j]) * (x - j))
    return out.tobytes()


def spoken(text: str, synthesizer: Synthesizer) -> bytes:
    """`text` said by the synthesizer, as 16-bit PCM at SAMPLE_RATE between two pauses."""
    audio = resample(b"".join(synthesizer.synthesize(text)), synthesizer.sample_rate)
    pause = b"\x00\x00" * round(PAUSE_S * SAMPLE_RATE)
    return pause + audio + pause
