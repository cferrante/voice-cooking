"""The echo spike's turn logic (row 002.4): what the cook said, from just before voice detection
fired until it stopped, is played back once. Pure: no audio device, no Pipecat."""

from voice.echo import Echo


def pcm(n: int, value: int = 1) -> bytes:
    """n samples of 16-bit PCM, all the same value."""
    return value.to_bytes(2, "little", signed=True) * n


def test_nothing_is_played_without_speech() -> None:  # AC 1
    echo = Echo(pre_roll_bytes=8, max_bytes=100)
    echo.audio(pcm(10))
    assert echo.speech_stopped() == b""


def test_the_utterance_keeps_the_audio_just_before_speech_was_detected() -> None:  # AC 1
    echo = Echo(pre_roll_bytes=8, max_bytes=100)
    echo.audio(pcm(10, 1))  # older than the pre-roll: dropped
    echo.audio(pcm(4, 2))  # the last 8 bytes before detection: kept
    echo.speech_started()
    echo.audio(pcm(3, 3))
    assert echo.speech_stopped() == pcm(4, 2) + pcm(3, 3)


def test_each_utterance_is_played_once() -> None:  # AC 1
    echo = Echo(pre_roll_bytes=0, max_bytes=100)
    echo.speech_started()
    echo.audio(pcm(2, 5))
    assert echo.speech_stopped() == pcm(2, 5)
    assert echo.speech_stopped() == b""


def test_a_long_utterance_is_capped_on_a_sample_boundary() -> None:  # AC 1
    echo = Echo(pre_roll_bytes=0, max_bytes=7)
    echo.speech_started()
    echo.audio(pcm(10))
    assert echo.speech_stopped() == pcm(3)
