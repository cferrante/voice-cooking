"""The page's wire format over the WebSocket, both ways.

- Audio: a binary message of 16-bit little-endian mono PCM at 16 kHz, at most one second.
- Control: a text message holding a JSON object with a string `type`, at most 4096 characters.

Anything else is refused with `WireError`, so a page can't make the agent hold unbounded data.
"""

import json
from dataclasses import dataclass, field
from typing import Any

SAMPLE_RATE = 16_000
CHANNELS = 1
SAMPLE_BYTES = 2
MAX_AUDIO_BYTES = SAMPLE_RATE * SAMPLE_BYTES * CHANNELS
MAX_TEXT_CHARS = 4096


class WireError(ValueError):
    """A message the wire format doesn't allow."""


@dataclass(frozen=True)
class Audio:
    pcm: bytes


@dataclass(frozen=True)
class Message:
    type: str
    fields: dict[str, Any] = field(default_factory=dict)


def decode(data: bytes | str) -> Audio | Message:
    if isinstance(data, bytes):
        if not data or len(data) % SAMPLE_BYTES or len(data) > MAX_AUDIO_BYTES:
            raise WireError(f"audio must be 1 to {MAX_AUDIO_BYTES} bytes of whole samples, got {len(data)}")
        return Audio(data)
    if len(data) > MAX_TEXT_CHARS:
        raise WireError(f"a control message is at most {MAX_TEXT_CHARS} characters, got {len(data)}")
    try:
        body = json.loads(data)
    except ValueError:
        raise WireError("a control message must be JSON") from None
    if not isinstance(body, dict) or not isinstance(body.get("type"), str):
        raise WireError("a control message must be a JSON object with a string type")
    kind = body.pop("type")
    return Message(kind, body)


def encode(message_type: str, /, **fields: Any) -> str:
    return json.dumps({"type": message_type, **fields})
