"""The recipe check: what the assistant makes of a recipe from Mealie, in counts (criterion 26 of step
008). It follows the recipe as a cook does: every step, a timer on each, and a question about each
ingredient."""

import re
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlsplit

from cooking.aloud import aloud
from cooking.commands import respond
from cooking.recipe import Ingredient, Recipe
from cooking.session import Session
from cooking.timer import gives_several, length_in
from mealie.reply import recipe_from
from measure.from_recipe import from_recipe

# What is left of an amount after `aloud` when the rules don't know it: a fraction, a range, a price
# ("dollar two point five seven"), or a number with a short unit, such as "2 c" or "2 T". A decimal is
# said as a person would: "1 point 8 kilograms".
_UNSAID = re.compile(
    r"[¼-¾⅐-⅞⁰-₉⁄$£€]|\d\s*/\s*\d|\d\s*[-–—]\s*\d|(?:\d|\b(?:half|thirds?|quarters?|fifths?|sixths?|eighths?|tenths?|sixteenths?)\b)"
    r"\s*(?!(?:st|nd|rd|th|[fx])\b)[b-df-hj-np-tv-z]{1,4}\b",
    re.IGNORECASE,
)
# "The second layer" gives no time, so "second" counts only after a number.
_TIME = re.compile(r"\b(?:seconds|(?<=\d[ -])second|secs?|minutes?|mins?|hours?|hrs?)\b", re.IGNORECASE)
_NAMED_BEFORE = re.compile(r"\b(?:with|cut|into)\b", re.IGNORECASE)  # what follows isn't the ingredient's name


@dataclass(frozen=True)
class Checked:
    website: str
    steps: int  # loaded, against those that Mealie shows
    mealie_steps: int
    ingredients: int
    mealie_ingredients: int
    own_line: int  # ingredients whose question gets their own line, alone or among others
    unsaid: int = 0  # steps and lines with an amount that isn't said as a person would
    untimed: int = 0  # steps that give a time, and no timer starts
    several: int = 0  # steps that give more than one time, of which only the first gets a timer
    made_up: int = 0  # replies that say something the recipe doesn't
    faults: list[str] = field(default_factory=list)  # each of them, with the recipe's text

    @property
    def is_whole(self) -> bool:
        return (self.steps, self.ingredients) == (self.mealie_steps, self.mealie_ingredients)


def check(reply: object) -> Checked:
    """The counts for Mealie's reply. It raises what `recipe_from` does."""
    recipe = recipe_from(reply)
    given: dict[str, Any] = reply if isinstance(reply, dict) else {}
    unasked = [i.line for i in recipe.ingredients if not _gets_its_line(i, recipe)]
    unsaid = [text for text in (*(i.line for i in recipe.ingredients), *recipe.steps) if _UNSAID.search(aloud(text))]
    untimed = [step for step in recipe.steps if _TIME.search(step) and length_in(step) is None]
    several = [step for step in recipe.steps if length_in(step) and gives_several(step)]
    made_up = [said for said in _replies(recipe) if not from_recipe(said, recipe)]
    return Checked(
        website=_website(given.get("orgURL")),
        steps=len(recipe.steps),
        mealie_steps=_shown(given, "recipeInstructions", "text"),
        ingredients=len(recipe.ingredients),
        mealie_ingredients=_shown(given, "recipeIngredient", "display"),
        own_line=len(recipe.ingredients) - len(unasked),
        unsaid=len(unsaid),
        untimed=len(untimed),
        several=len(several),
        made_up=len(made_up),
        faults=[
            *(f"not found: {line}" for line in unasked),
            *(f"can't say: {text}" for text in unsaid),
            *(f"no timer: {step}" for step in untimed),
            *(f"only the first time: {step}" for step in several),
            *(f"made up: {said}" for said in made_up),
        ],
    )


def _shown(reply: dict[str, Any], part: str, text: str) -> int:
    return sum(bool(str(entry[text]).strip()) for entry in reply[part])


def _website(address: object) -> str:
    try:
        host = urlsplit(address).hostname if isinstance(address, str) else None
    except ValueError:
        host = None
    return (host or "None given").removeprefix("www.")


def _asked_as(ingredient: Ingredient) -> str:
    """What a cook might call it: its name in Mealie or, with none, the last two words that can name it
    in the first part of its line that has any: "olive oil" for "1 ½ tbsp olive oil, plus more".
    Empty when the line names nothing: "4 pounds, cut into pieces"."""
    if ingredient.name:
        return ingredient.name
    named = _NAMED_BEFORE.split(re.sub(r"\([^)]*\)", " ", ingredient.line))[0]
    parts = re.split(r",|\b(?:and|or|to|for)\b", named)
    called = Recipe("", tuple(map(Ingredient, parts)), ()).names()
    return " ".join(called[0].split()[-2:]) if called else ""


def _gets_its_line(ingredient: Ingredient, recipe: Recipe) -> bool:
    said = respond(Session(recipe), f"How much {_asked_as(ingredient)}?", now_ns=0)
    return said.action == "how_much" and ingredient.line in (said.source or "")


def _replies(recipe: Recipe) -> list[str]:
    """Every reply of a session that visits each step, times it, and asks about each ingredient."""
    session, now = Session(recipe), 0
    said = [session.start().text, session.back().text]
    for ingredient in recipe.ingredients:
        said.append(respond(session, f"How much {_asked_as(ingredient)}?", now_ns=now).text)
    for _ in recipe.steps:
        asked = ("repeat", "what step am I on", "start the timer", "start the timer", "how long is left")
        said += [respond(session, words, now_ns=now).text for words in asked]
        while (ends := session.next_end_ns()) is not None:
            now = ends
            if (done := session.timer_done(now)) is None:
                break
            said.append(done.text)
        said.append(respond(session, "next", now_ns=now).text)
    return said
