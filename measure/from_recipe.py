"""Whether a reply says only what the recipe does: the "Made-up answers" of docs/results.md."""

import re

from cooking.commands import UNKNOWN_REPLY
from cooking.recipe import Recipe
from cooking.session import NO_TIME_REPLY, NOT_FOUND_REPLY, NOT_UNDERSTOOD_REPLY
from cooking.timer import length_in, spoken

_CLAIMS_NOTHING = ("", UNKNOWN_REPLY, NO_TIME_REPLY, NOT_FOUND_REPLY, NOT_UNDERSTOOD_REPLY)
_LINES = re.compile(r"The ingredient list says: (.+)\.", re.DOTALL)


def from_recipe(reply: str, recipe: Recipe) -> bool:
    """Whether every amount, time and step in `reply` is the recipe's own. The forms of each reply are
    written again here, not taken from the session, so that a fault there can't hide itself."""
    if reply in _CLAIMS_NOTHING or _is_step(reply, recipe):
        return True
    if (listed := _LINES.fullmatch(reply)) is not None:
        return _are_lines(listed[1], [ingredient.line for ingredient in recipe.ingredients])
    return any(_is_timer(reply, number, step) for number, step in enumerate(recipe.steps, 1))


def _is_step(reply: str, recipe: Recipe) -> bool:
    before = ("", f"{recipe.title}. ", "That's the last step. ", "This is the first step. ")
    total = len(recipe.steps)
    return any(reply == f"{b}Step {n} of {total}: {step}" for b in before for n, step in enumerate(recipe.steps, 1))


def _are_lines(said: str, lines: list[str]) -> bool:
    """Whether `said` is lines of the list, in its order. A line may hold "; and " itself."""
    return any(
        said == line
        or (said.startswith(f"{line}; and ") and _are_lines(said.removeprefix(f"{line}; and "), lines[place + 1 :]))
        for place, line in enumerate(lines)
    )


def _is_timer(reply: str, number: int, step: str) -> bool:
    length = length_in(step)
    if length is None:
        return False
    told = spoken(length.seconds)
    recipes = "" if told == length.said else f" The recipe says {length.said}."
    if reply in (f"Timer started for step {number}: {told}.{recipes}", f"The step {number} timer is done.{recipes}"):
        return True
    running = re.fullmatch(rf"The step {number} timer is already running: (.+) left\.", reply)
    return running is not None and any(running[1] == spoken(left) for left in range(length.seconds + 1))
