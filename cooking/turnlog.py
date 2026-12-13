"""One turn of a session as one JSON line (decision 008): the record later steps measure against."""

import json
from dataclasses import asdict, dataclass

SOURCES = ("text", "voice")


@dataclass(frozen=True)
class Turn:
    time: str  # when the turn ended, RFC 3339 with offset
    input: str  # what the cook said, as received
    action: str  # what the session did
    reply: str  # what the cook was told
    step_before: int
    step_after: int
    match_us: int  # time to choose the action, microseconds
    turn_us: int  # time for the whole turn, microseconds
    source: str = "text"  # how the cook gave it: "text" (typed) or "voice" (spoken)
    stt_us: int | None = None  # voice only: time to turn speech into text, microseconds
    reply_start_us: int | None = None  # voice only: end of speech to first reply audio, microseconds

    def __post_init__(self) -> None:
        if self.source not in SOURCES:
            raise ValueError(f"source must be one of {SOURCES}, got {self.source!r}")
        timings = (self.stt_us, self.reply_start_us)
        if self.source == "voice":
            if any(t is None or t < 0 for t in timings):
                raise ValueError("a voice turn holds stt_us and reply_start_us, each zero or more")
        elif any(t is not None for t in timings):
            raise ValueError("only a voice turn holds stt_us and reply_start_us")

    def line(self) -> str:
        """The turn as one JSON line; a typed turn's line leaves out the speech timings."""
        fields = {name: value for name, value in asdict(self).items() if value is not None}
        return json.dumps(fields, ensure_ascii=False) + "\n"
