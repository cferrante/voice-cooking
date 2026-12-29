"""One turn of a session as one JSON line (decision 008): the record later steps measure against."""

import json
from dataclasses import asdict, dataclass

SOURCES = ("text", "voice", "timer")


@dataclass(frozen=True)
class Turn:
    time: str  # when the turn ended, RFC 3339 with offset
    recipe: str  # the recipe's title, never the link it came from: that gives access to it
    input: str  # what the cook said, as received
    action: str  # what the session did
    reply: str  # what the cook was told
    step_before: int
    step_after: int
    match_us: int | None  # time to choose the action, microseconds; a cook's turn only
    turn_us: int | None  # time for the whole turn, microseconds; a cook's turn only
    source: str = "text"  # "text" (typed) or "voice" (spoken) by the cook, or "timer" (its end)
    stt_us: int | None = None  # voice only: time to turn speech into text, microseconds
    reply_start_us: int | None = None  # voice only: end of speech to first reply audio, microseconds
    timer_step: int | None = None  # timer only: the step the timer came from

    @classmethod
    def timer_done(cls, *, time: str, recipe: str, reply: str, step: int, timer_step: int) -> Turn:
        """The line for a timer's end: the cook said nothing, so nothing was matched or timed.
        `step` is where the cook is; `timer_step` is where the timer came from."""
        return cls(time, recipe, "", "timer_done", reply, step, step, None, None, source="timer", timer_step=timer_step)

    def __post_init__(self) -> None:
        if self.source not in SOURCES:
            raise ValueError(f"source must be one of {SOURCES}, got {self.source!r}")
        if self.source == "timer":
            if self.timer_step is None:
                raise ValueError("a timer line holds timer_step")
            if self.input:
                raise ValueError("a timer line has no input")
            if self.match_us is not None or self.turn_us is not None:
                raise ValueError("a timer line holds no match_us or turn_us")
        else:
            if self.timer_step is not None:
                raise ValueError("only a timer line holds timer_step")
            if self.match_us is None or self.turn_us is None:
                raise ValueError("a cook's turn holds match_us and turn_us")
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
