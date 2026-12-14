"""A step's length, read from its text by fixed rules (decision 023)."""

import re
from dataclasses import dataclass

_SECONDS = {"second": 1, "minute": 60, "hour": 3600}
_UNIT = r"(?P<unit>second|minute|hour)s?\b"
# A whole number, or a range of two joined by "to" or a dash, then a unit right after it.
_LENGTH = re.compile(
    rf"\b(?P<low>\d+)(?:\s*(?:to|-|–)\s*(?P<high>\d+))?\s+{_UNIT}",
    re.IGNORECASE,
)
# A second length straight after the first ("1 hour 20 minutes"), which the rules don't add up.
_MORE = re.compile(rf"\s*(?:and\s+)?\d+\s+{_UNIT}", re.IGNORECASE)


@dataclass(frozen=True)
class Length:
    seconds: int  # what the timer counts: a range's shorter end
    said: str  # the recipe's own words for it: "2 to 3 minutes"


def length_in(step: str) -> Length | None:
    """The first length the step gives, or None when it gives none the rules can read."""
    found = _LENGTH.search(step)
    if found is None or _MORE.match(step, found.end()):
        return None
    numbers = [int(found["low"])] + ([int(found["high"])] if found["high"] else [])
    return Length(seconds=min(numbers) * _SECONDS[found["unit"].lower()], said=found[0])
