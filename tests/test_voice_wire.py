"""The page's wire format (row 002.4): audio as binary messages of 16-bit PCM, control as JSON
text. Each message is bounded, so a page can't make the agent hold unbounded data."""

import json

import pytest

from voice.wire import MAX_AUDIO_BYTES, MAX_TEXT_CHARS, SAMPLE_RATE, Audio, Message, WireError, decode, encode


def test_audio_is_16_bit_mono_pcm_at_16_khz() -> None:  # AC 1
    assert SAMPLE_RATE == 16_000
    assert MAX_AUDIO_BYTES == SAMPLE_RATE * 2  # one second per message
    assert decode(b"\x01\x00\xff\x7f") == Audio(b"\x01\x00\xff\x7f")


@pytest.mark.parametrize("bad", [b"", b"\x01", b"\x00" * (MAX_AUDIO_BYTES + 2)])
def test_audio_that_is_empty_odd_or_too_long_is_refused(bad: bytes) -> None:  # AC 1
    with pytest.raises(WireError):
        decode(bad)


def test_control_is_a_json_object_with_a_type() -> None:  # AC 1
    assert decode('{"type": "ping", "t": 12.5}') == Message("ping", {"t": 12.5})


@pytest.mark.parametrize(
    "bad",
    ["not json", "[1, 2]", '{"t": 1}', '{"type": 3}', json.dumps({"type": "x", "pad": "a" * MAX_TEXT_CHARS})],
)
def test_control_that_is_malformed_or_too_long_is_refused(bad: str) -> None:  # AC 1
    with pytest.raises(WireError):
        decode(bad)


def test_encode_writes_what_decode_reads() -> None:  # AC 1
    text = encode("reply_started", delay_ms=3)
    assert json.loads(text) == {"type": "reply_started", "delay_ms": 3}
    assert decode(text) == Message("reply_started", {"delay_ms": 3})
