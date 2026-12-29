"""Contract tests (AC 13, decision 017): every `Synthesizer` and `Transcriber`, stand-in or adapter,
keeps the same promise, so one can replace another. Cases that load a model are marked `model` and run in
make verify only (decision 015)."""

from collections.abc import Iterator

import pytest

from measure.speech import spoken
from tests.standins import StandInSynthesizer, StandInTranscriber
from voice.interfaces import Synthesizer, Transcriber
from voice.wire import SAMPLE_RATE

REPLY = "Step 2 of 6: Melt the butter in a nonstick pan over medium-low heat until it foams. Then stir."
# A voice says a character in about 0.03 to 0.15 seconds; outside that, audio is missing or wrong.
FASTEST_S, SLOWEST_S = 0.03, 0.15


@pytest.fixture(scope="module", params=["stand-in", pytest.param("piper", marks=pytest.mark.model)])
def synthesizer(request: pytest.FixtureRequest) -> Synthesizer:
    if request.param == "stand-in":
        return StandInSynthesizer()
    from voice.tts_piper import PiperSynthesizer

    return PiperSynthesizer.installed()


def test_it_meets_the_interface(synthesizer: Synthesizer) -> None:  # AC 13
    assert isinstance(synthesizer, Synthesizer)
    assert isinstance(synthesizer.sample_rate, int) and 8_000 <= synthesizer.sample_rate <= 48_000


def test_audio_comes_in_chunks_as_it_is_made(synthesizer: Synthesizer) -> None:  # AC 13
    chunks = synthesizer.synthesize(REPLY)
    assert isinstance(chunks, Iterator)  # lazy: the first chunk can play before the last is made


def test_each_chunk_is_whole_16_bit_samples(synthesizer: Synthesizer) -> None:  # AC 13
    chunks = list(synthesizer.synthesize(REPLY))
    assert chunks, "no audio"
    for chunk in chunks:
        assert isinstance(chunk, bytes) and chunk and len(chunk) % 2 == 0


def test_the_audio_lasts_about_as_long_as_the_text(synthesizer: Synthesizer) -> None:  # AC 13
    seconds = sum(len(c) for c in synthesizer.synthesize(REPLY)) / 2 / synthesizer.sample_rate
    assert FASTEST_S * len(REPLY) <= seconds <= SLOWEST_S * len(REPLY), f"{seconds:.2f} s for {len(REPLY)} characters"


def test_the_audio_is_not_silent(synthesizer: Synthesizer) -> None:  # AC 13
    if isinstance(synthesizer, StandInSynthesizer):
        pytest.skip("the stand-in speaks silence by design")
    audio = b"".join(synthesizer.synthesize(REPLY))
    loudest = max(abs(int.from_bytes(audio[i : i + 2], "little", signed=True)) for i in range(0, len(audio), 2))
    assert loudest > 1000, f"peak sample {loudest} of 32767"


SAID = "Crack the eggs into the bowl."


@pytest.fixture(scope="module", params=["stand-in", pytest.param("whisper", marks=pytest.mark.model)])
def transcriber(request: pytest.FixtureRequest) -> Transcriber:
    if request.param == "stand-in":
        return StandInTranscriber(SAID)
    from voice.stt_whisper import WhisperTranscriber

    return WhisperTranscriber.installed()


@pytest.fixture(scope="module")
def piper() -> Synthesizer:
    """Speech for the Whisper case to hear; only a `model` case asks for it."""
    from voice.tts_piper import PiperSynthesizer

    return PiperSynthesizer.installed()


def test_a_transcriber_meets_the_interface(transcriber: Transcriber) -> None:  # AC 13
    assert isinstance(transcriber, Transcriber)


def test_silence_is_heard_as_nothing(transcriber: Transcriber) -> None:  # AC 13
    assert transcriber.transcribe(b"\x00\x00" * SAMPLE_RATE) == ""


def test_speech_is_heard_as_its_words(transcriber: Transcriber, request: pytest.FixtureRequest) -> None:  # AC 13
    if isinstance(transcriber, StandInTranscriber):
        audio = b"\x01\x00"  # the stand-in hears its text in any sound
    else:
        audio = spoken(SAID, request.getfixturevalue("piper"))
    heard = transcriber.transcribe(audio)
    words = heard.lower().strip(" .").split()
    assert words[:2] == ["crack", "the"] and "eggs" in words and "bowl" in words, heard
