"""Whether a reply says only what the recipe does: the "Made-up answers" of docs/results.md."""

import re
from collections.abc import Iterator
from fractions import Fraction
from itertools import pairwise
from unicodedata import normalize

from cooking.commands import UNKNOWN_REPLY
from cooking.recipe import Recipe
from cooking.session import (
    NO_TIME_REPLY,
    NO_TIMER_REPLY,
    NOT_FOUND_REPLY,
    NOT_UNDERSTOOD_REPLY,
    ONLY_FIRST_REPLY,
)
from cooking.timer import spoken

_CLAIMS_NOTHING = ("", UNKNOWN_REPLY, NO_TIME_REPLY, NO_TIMER_REPLY, NOT_FOUND_REPLY, NOT_UNDERSTOOD_REPLY)
# Each time a step gives, with the shorter end of a range. `cooking.timer` reads fewer forms, and has its
# own rules: a time that only this one reads gets no timer, which the recipe check counts by itself.
_NUMBER = r"\d+\s*[¼-¾⅐-⅞]|\d+\s+\d+/\d+|\d+/\d+|\d*\.\d+|\d+|[¼-¾⅐-⅞]"
_TIME = re.compile(
    rf"(?<![\d./])(?P<low>{_NUMBER})(?:\s*(?:to|or|and|[-–—])\s*(?P<high>{_NUMBER}))?\s+(?P<unit>second|minute|hour)s?\b",
    re.IGNORECASE,
)
_SECONDS = {"second": 1, "minute": 60, "hour": 3600}
_LINES = re.compile(r"The ingredient list says: (.+)\.", re.DOTALL)


def from_recipe(reply: str, recipe: Recipe) -> bool:
    """Whether every amount, time and step in `reply` is the recipe's own. The forms of each reply are
    written again here, not taken from the session, so that a fault there can't hide itself."""
    if reply in _CLAIMS_NOTHING or _is_step(reply, recipe):
        return True
    if (listed := _LINES.fullmatch(reply)) is not None:
        return _are_lines(listed[1], [ingredient.line for ingredient in recipe.ingredients])
    if all(_is_of_a_timer(told, recipe) for told in re.split(r"(?<=\.) (?=The step|Say which)", reply)):
        return True
    return any(_is_timer(reply, number, step) for number, step in enumerate(recipe.steps, 1))


def _is_step(reply: str, recipe: Recipe) -> bool:
    before = ("", f"{recipe.title}. ", "That's the last step. ", "This is the first step. ")
    total = len(recipe.steps)
    if reply in [f"Step {n} of {total}." for n in range(1, total + 1)]:
        return True
    return any(reply == f"{b}Step {n} of {total}: {step}" for b in before for n, step in enumerate(recipe.steps, 1))


def _are_lines(said: str, lines: list[str]) -> bool:
    """Whether `said` is lines of the list, in its order. A line may hold "; and " itself."""
    return any(
        said == line
        or (said.startswith(f"{line}; and ") and _are_lines(said.removeprefix(f"{line}; and "), lines[place + 1 :]))
        for place, line in enumerate(lines)
    )


def _is_of_a_timer(told: str, recipe: Recipe) -> bool:
    """Whether one sentence about the timers names only steps that give a time, and no longer a time."""
    if re.fullmatch(r"The step \d+ timer isn't running\.", told):  # whatever step was named
        return True
    left = re.fullmatch(r"The step (\d+) timer has (.+) left\.", told)
    if left is not None:
        return any(_can_be_left(left[2], seconds) for seconds in _seconds(int(left[1]), recipe))
    named = re.fullmatch(
        r"the step \d+ timer(?:(?:,| and) the step \d+ timer)*"
        r" (?:is|are) (?:stopped|already done|(?:still )?running)\.",
        told[:1].lower() + told[1:],
    ) or re.fullmatch(r'Say which one, such as "stop the step \d+ timer"\.', told)
    return named is not None and all(_seconds(int(number), recipe) for number in re.findall(r"\d+", told))


def _seconds(number: int, recipe: Recipe) -> list[int]:
    """The seconds of each time that step `number` gives; none with no such step."""
    return [seconds for step in recipe.steps[number - 1 : number] for seconds, _ in _times(step)] if number else []


def _can_be_left(told: str, seconds: int) -> bool:
    """Whether `told` is a time left on a timer of `seconds`: seconds, or "about" so many minutes."""
    if told.startswith("about "):
        return any(told == f"about {spoken(60 * minutes)}" for minutes in range(1, (seconds + 30) // 60 + 1))
    return any(told == spoken(left) for left in range(min(seconds, 59) + 1))


def _is_timer(reply: str, number: int, step: str) -> bool:
    if reply.startswith("Timer started") and reply.endswith(f" {ONLY_FIRST_REPLY}"):
        if _how_many_times(step) < 2:
            return False
        reply = reply.removesuffix(f" {ONLY_FIRST_REPLY}")
    return any(_tells(reply, number, seconds, said) for seconds, said in _times(step))


def _tells(reply: str, number: int, seconds: int, said: str) -> bool:
    told = spoken(seconds)
    recipes = "" if told == said else f" The recipe says {said}."
    if reply in (f"Timer started for step {number}: {told}.{recipes}", f"The step {number} timer is done.{recipes}"):
        return True
    running = re.fullmatch(rf"The step {number} timer is already running: (.+) left\.", reply)
    return running is not None and _can_be_left(running[1], seconds)


def _times(step: str) -> Iterator[tuple[int, str]]:
    """The seconds and the words of each time in `step`. "1 hour 20 minutes" is one time in two parts, and
    neither part alone is the recipe's."""
    in_parts = {end for a, b in _joined(step) for end in (a.end(), b.end())}
    for time in _TIME.finditer(step):
        if time.end() not in in_parts:
            shorter = min(_worth(n) for n in (time["low"], time["high"]) if n)
            yield int(shorter * _SECONDS[time["unit"].lower()]), time[0]


def _joined(step: str) -> list[tuple[re.Match[str], re.Match[str]]]:
    """The pairs that are two parts of one time."""
    between = re.compile(r"\s*,?\s*(?:and\s+)?")
    return [(a, b) for a, b in pairwise(_TIME.finditer(step)) if between.fullmatch(step, a.end(), b.start())]


def _how_many_times(step: str) -> int:
    return len(_TIME.findall(step)) - len(_joined(step))


def _worth(number: str) -> Fraction:
    plain = normalize("NFKC", re.sub(r"(?<=\d)(?=[¼-¾⅐-⅞])", " ", number)).replace("⁄", "/")
    return sum(map(Fraction, plain.split()), Fraction(0))
