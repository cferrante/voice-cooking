"""Collecting one utterance: what the cook said, from just before voice detection fired until it
stopped, returned once. Pure: no audio device, no Pipecat."""

from voice.utterance import Utterance


def pcm(n: int, value: int = 1) -> bytes:
    """n samples of 16-bit PCM, all the same value."""
    return value.to_bytes(2, "little", signed=True) * n


def test_nothing_is_returned_without_speech() -> None:  # AC 1
    utterance = Utterance(pre_roll_bytes=8, max_bytes=100)
    utterance.audio(pcm(10))
    assert utterance.speech_stopped() == b""


def test_the_utterance_keeps_the_audio_just_before_speech_was_detected() -> None:  # AC 1
    utterance = Utterance(pre_roll_bytes=8, max_bytes=100)
    utterance.audio(pcm(10, 1))  # older than the pre-roll: dropped
    utterance.audio(pcm(4, 2))  # the last 8 bytes before detection: kept
    utterance.speech_started()
    utterance.audio(pcm(3, 3))
    assert utterance.speech_stopped() == pcm(4, 2) + pcm(3, 3)


def test_each_utterance_is_returned_once() -> None:  # AC 1
    utterance = Utterance(pre_roll_bytes=0, max_bytes=100)
    utterance.speech_started()
    utterance.audio(pcm(2, 5))
    assert utterance.speech_stopped() == pcm(2, 5)
    assert utterance.speech_stopped() == b""


def test_a_long_utterance_is_capped_on_a_sample_boundary() -> None:  # AC 1
    utterance = Utterance(pre_roll_bytes=0, max_bytes=7)
    utterance.speech_started()
    utterance.audio(pcm(10))
    assert utterance.speech_stopped() == pcm(3)
