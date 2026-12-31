"""What the real speech detector reports, and what the rules make of it: step 006, AC 2, 4, 6 and 7.
The detector's model ships inside Pipecat, so the noise tests run in make verify-fast; those with
speech made by Piper are marked `model` (decision 015)."""

import random
import re
from array import array
from pathlib import Path
from typing import Any

import pytest

from measure.speech import spoken
from voice.interfaces import Synthesizer
from voice.microphone import NO_SOUND, READING_S, SPEECH_S, START_S, TOO_QUIET, Microphone, Notice, Reading, Stretch
from voice.pipeline import Detector  # Pipecat itself is imported only by voice.pipeline
from voice.wire import SAMPLE_RATE

READING = b"\x00\x00" * round(READING_S * SAMPLE_RATE)
CHUNK = SAMPLE_RATE // 50 * 2  # 20 ms, as the page sends


def silence(seconds: float) -> bytes:
    return b"\x00\x00" * round(seconds * SAMPLE_RATE)


def noise(seconds: float, decibels: float) -> bytes:
    """Steady noise, `decibels` below the loudest a signal can be; the same every run."""
    size, source = 32767 * 10 ** (decibels / 20), random.Random(0)
    return array("h", (round(source.gauss(0, size)) for _ in range(round(seconds * SAMPLE_RATE)))).tobytes()


def quiet_room(seconds: int) -> bytes:
    """What a working microphone gave in a quiet room: zeros, and in each second a few samples of 1."""
    return (silence(0.99) + b"\x01\x00" * (SAMPLE_RATE // 100)) * seconds


def quieter(pcm: bytes, decibels: float) -> bytes:
    return array("h", (round(x * 10 ** (-decibels / 20)) for x in array("h", pcm))).tobytes()


def states(detector: Any, pcm: bytes) -> list[str]:
    """The detector's state after each chunk of `pcm`."""
    detector.set_sample_rate(SAMPLE_RATE)
    return [detector._run_analyzer(pcm[i : i + CHUNK]).name for i in range(0, len(pcm), CHUNK)]


def readings(pcm: bytes) -> list[Reading]:
    told: list[Reading] = []
    states(Detector(told.append), pcm)
    return told


def judged(pcm: bytes) -> tuple[list[str], list[Stretch]]:
    """The notices shown and the stretches of speech found, with no reply playing."""
    microphone = Microphone()
    events = [event for reading in readings(pcm) for event in microphone.read(reading, playing=False)]
    return [e.text for e in events if isinstance(e, Notice)], [e for e in events if isinstance(e, Stretch)]


def test_there_is_a_reading_for_each_32_ms_of_sound() -> None:  # AC 1
    assert len(readings(noise(3.2, -50))) == round(3.2 / READING_S)


def test_the_level_follows_the_sound_and_fades_after_it() -> None:  # AC 1
    faint, loud = readings(noise(2, -60))[-1], readings(noise(2, -30))[-1]
    assert 0 < faint.level < loud.level < 1
    after = readings(noise(2, -30) + silence(2))[-1]
    assert after.silent and 0 < after.level < 0.01


def test_the_limit_told_is_the_detectors_own() -> None:  # AC 1: the page's mark follows it
    told: list[Reading] = []
    detector: Any = Detector(told.append)
    detector.set_sample_rate(SAMPLE_RATE)
    detector.set_params(detector.params.model_copy(update={"min_volume": 0.4}))
    states(detector, noise(1, -50))
    assert {reading.limit for reading in told} == {0.4}


@pytest.mark.parametrize(
    ("count", "level", "accepted"),
    [
        (2, 0.6, True),  # 0.064 s, at the limit
        (1, 0.9, False),  # a click
        (50, 0.59, False),  # quiet speech, however long
    ],
)
def test_speech_counts_after_two_readings_at_the_limit(  # step 010, AC 1, 2
    count: int, level: float, accepted: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    pipecats_own: Any = Detector.__bases__[0]
    speech = iter([True] * count + [False] * 10)
    monkeypatch.setattr(pipecats_own, "voice_confidence", lambda *_: 0.9 if next(speech) else 0.0)
    monkeypatch.setattr(pipecats_own, "_get_smoothed_volume", lambda *_: level)
    detector: Any = Detector(lambda _reading: None)
    detector.set_sample_rate(SAMPLE_RATE)
    seen = [detector._run_analyzer(READING).name for _ in range(count + 10)]
    assert ("SPEAKING" in seen) == accepted


@pytest.mark.parametrize(
    ("term", "lengths"), [("Heard", [START_S]), ("Too quiet", [START_S, SPEECH_S]), ("Volume limit", [START_S])]
)
def test_the_glossary_gives_the_programs_lengths(term: str, lengths: list[float]) -> None:  # Step 010, AC 1
    glossary = (Path(__file__).parents[1] / "docs" / "glossary.md").read_text(encoding="utf-8")
    [entry] = re.findall(rf"^## {term}\n(.*?)(?=^## |\Z)", glossary, re.DOTALL | re.MULTILINE)
    assert [float(length) for length in re.findall(r"([\d.]+) seconds", entry)] == lengths


def test_only_exact_zeros_are_silent() -> None:  # AC 2, 14
    assert all(r.silent for r in readings(silence(1)))
    faint = readings(b"\x01\x00" * SAMPLE_RATE)
    assert not any(r.silent for r in faint)
    assert all(r.level == 0 for r in faint)  # too faint to measure, so the level can't tell them apart


def test_a_quiet_room_shows_nothing() -> None:  # AC 14
    assert judged(quiet_room(12)) == ([], [])


def test_silence_is_told() -> None:  # AC 2
    assert judged(noise(1, -50) + silence(7)) == ([NO_SOUND], [])


@pytest.mark.parametrize("decibels", [-55, -30])  # below the volume limit, and above it
def test_steady_noise_shows_nothing(decibels: float) -> None:  # AC 7
    assert judged(noise(30, decibels) + silence(2)) == ([], [])


@pytest.fixture(scope="module")
def piper() -> Synthesizer:
    from voice.tts_piper import PiperSynthesizer

    return PiperSynthesizer.installed(steady=True)  # the same audio every run (decision 012)


COMMANDS = ["next", "repeat that", "how much butter?", "start the timer"]


@pytest.mark.model
@pytest.mark.parametrize("said", COMMANDS)
def test_a_command_at_full_volume_is_heard_and_shows_nothing(said: str, piper: Synthesizer) -> None:  # AC 6
    shown, stretches = judged(silence(1) + spoken(said, piper) + silence(2))
    assert shown == []
    assert [s.heard for s in stretches] == [True] and stretches[0].peak > 0.8


@pytest.mark.model
@pytest.mark.parametrize("said", COMMANDS)
def test_a_command_40_db_quieter_is_too_quiet(said: str, piper: Synthesizer) -> None:  # AC 4
    pcm = silence(1) + quieter(spoken(said, piper), 40) + silence(2)
    shown, stretches = judged(pcm)
    assert shown == [TOO_QUIET]
    assert [s.heard for s in stretches] == [False] and 0.4 < stretches[0].peak < 0.6
    assert "SPEAKING" not in states(Detector(lambda _reading: None), pcm)  # so no turn starts


@pytest.mark.model
@pytest.mark.parametrize("decibels", [0, 30, 35])
def test_the_detector_decides_as_it_does_without_the_readings(decibels: float, piper: Synthesizer) -> None:  # AC 6
    pcm = b"".join(silence(1) + quieter(spoken(said, piper), decibels) + silence(1) for said in COMMANDS)
    ours = Detector(lambda _reading: None)
    plain = Detector.__bases__[0](params=ours.params)
    assert states(ours, pcm) == states(plain, pcm)
