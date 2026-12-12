"""One turn of a session as one JSON line (decision 008): the record later steps measure against."""

import json
from dataclasses import asdict, dataclass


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

    def line(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False) + "\n"
