"""A step's length, read from its text by fixed rules (decisions 023 and 045)."""

import re
from dataclasses import dataclass
from fractions import Fraction
from unicodedata import normalize

_SECONDS = {"second": 1, "minute": 60, "hour": 3600}
_UNIT = r"(?P<unit>second|minute|hour)s?\b"
# The longest form first, so that a fraction is read whole: "1 ½", "1 1/2", "1/2", "1.5", "1", "½".
# The slash may be the fraction slash, U+2044.
_NUMBER = r"(?:\d+\s*[¼-¾⅐-⅞]|\d+\s+\d+[/⁄][1-9]\d*|\d+[/⁄][1-9]\d*|\d+\.\d+|\d+|[¼-¾⅐-⅞])"
# A number, or a range of two joined by "to", "or" or a dash, then a unit right after it.
_LENGTH = re.compile(
    # A number straight after a point, comma or slash is the end of another one: "1,5 hours" gives
    # no length, never its last part.
    rf"\b(?<![\d.,/⁄])(?P<low>{_NUMBER})(?:\s*(?:to|or|[-–—])\s*(?P<high>{_NUMBER}))?\s+{_UNIT}",
    re.IGNORECASE,
)
# A second length straight after the first ("1 hour 20 minutes"), which the rules don't add up.
_MORE = re.compile(rf"\s*,?\s*(?:and\s+)?\d+\s+{_UNIT}", re.IGNORECASE)
_IN_WORDS = r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten)"
# Before a length, another number joined to it that the rules can't read: the shorter end of a range, as
# in "1 ³/₄ to 2 hours", "between 5 and 10 minutes" and "one to 2 minutes", or the whole number of
# "1 plus 1/2 hours". The length alone could overcook, or undercook.
_JOINED = re.compile(
    rf"(?:[\d¼-¾⅐-⅞₀-₉]|{_IN_WORDS})\s*(?:to|or|and|plus|[-–—&+])\s*(?:an?\s+)?$",
    re.IGNORECASE,
)
_WHOLE_IN_WORDS = re.compile(rf"{_IN_WORDS}\s+$", re.IGNORECASE)  # "one 1/2 hour"


@dataclass(frozen=True)
class Length:
    seconds: int  # what the timer counts: a range's shorter end
    said: str  # the recipe's own words for it: "2 to 3 minutes"


def length_in(step: str) -> Length | None:
    """The first length the step gives, or None when it gives none the rules can read."""
    found = _LENGTH.search(step)
    if found is None or _MORE.match(step, found.end()) or _JOINED.search(step[: found.start()]):
        return None
    low = _worth(found["low"])
    if low < 1 and _WHOLE_IN_WORDS.search(step[: found.start()]):
        return None
    if found["high"] and _worth(found["high"]) < low:  # "1-1/2 hours" may mean one and a half
        return None
    seconds = low * _SECONDS[found["unit"].lower()]
    return Length(int(seconds), said=found[0]) if seconds > 0 and seconds.denominator == 1 else None


def timed_sentence(step: str) -> str:
    """The sentence that holds the time `length_in` reads; the whole step when there is none."""
    found = _LENGTH.search(step)
    if found is None:
        return step
    ends = [end.end() for end in re.finditer(r"[.!?]\s+", step)]
    start = max((end for end in ends if end <= found.start()), default=0)
    return step[start : min((end for end in ends if end >= found.end()), default=len(step))].strip()


def gives_several(step: str) -> bool:
    """Whether the step gives a time after the one that `length_in` reads, in any form with a number."""
    return len(_LENGTH.findall(step)) > 1


def _worth(number: str) -> Fraction:
    """What a number is worth, exactly: "1½", "1 1/2" and "1.5" are the same."""
    apart = re.sub(r"(?<=\d)(?=[¼-¾⅐-⅞])", " ", number)
    return sum((Fraction(part) for part in normalize("NFKC", apart).replace("⁄", "/").split()), Fraction(0))


@dataclass(frozen=True)
class Timer:
    name: str  # what the cook calls it: "step 3 timer". Nothing else works it out from the step
    step: int  # the step it was started on, which the cook may since have left
    seconds: int
    said: str  # the recipe's words for its length
    ends_ns: int  # on the caller's monotonic clock, in nanoseconds
    sentence: str  # the recipe's, that gives the time: shown beside the name, and not spoken

    def ranged(self) -> str:
        """What a reply adds when the recipe's words differ from how the length is spoken: a range,
        so the cook knows to judge, or a length such as "90 seconds" spoken as "1 minute 30 seconds"."""
        return f" The recipe says {self.said}." if spoken(self.seconds) != self.said else ""


def spoken(seconds: int) -> str:
    """A number of seconds as a cook hears it: "2 minutes", "1 minute 5 seconds"."""
    if seconds < 0:
        raise ValueError(f"a negative time can't be spoken: {seconds}")
    parts = []
    for unit, size in (("hour", 3600), ("minute", 60), ("second", 1)):
        count, seconds = divmod(seconds, size)
        if count:
            parts.append(f"{count} {unit}" + ("s" if count != 1 else ""))
    return " ".join(parts) or "0 seconds"
