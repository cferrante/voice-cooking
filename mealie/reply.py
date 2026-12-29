"""Mealie's reply for one recipe, turned into the `Recipe` that a session follows (step 008). No
network. Field names are those of Mealie v3.32.0."""

from typing import Any

from cooking.recipe import Ingredient, Recipe
from mealie.words import joined, words


class NotARecipe(ValueError):
    """The reply isn't in the form that Mealie gives a recipe."""


class NoSteps(ValueError):
    """The recipe has no steps, so there is nothing to follow."""


def recipe_from(reply: object) -> Recipe:
    lines = (_ingredient(_object(line)) for line in _get(reply, "recipeIngredient", list))
    recipe = Recipe(
        title=words(_get(reply, "name", str)),
        ingredients=tuple(line for line in lines if line.line),
        steps=_steps(_get(reply, "recipeInstructions", list)),
        id=_get(reply, "id", str),
    )
    if not recipe.steps:
        raise NoSteps
    return recipe


def _ingredient(given: dict[str, Any]) -> Ingredient:
    """Only the line is used for the amount: `quantity` is 0 when a recipe gives none."""
    food = given.get("food")
    name = None if food is None else words(_get(food, "name", str))
    return Ingredient(words(_get(given, "display", str)), name=name or None)


def _steps(given: list[Any]) -> tuple[str, ...]:
    """The steps that hold words. `title` is the heading of the section that starts there; the
    heading of an empty step goes to the next one."""
    steps: list[str] = []
    headings: list[str] = []
    for step in given:
        if _object(step).get("title") is not None:
            headings.append(words(_get(step, "title", str)))
        if text := words(_get(step, "text", str)):
            steps.append(joined([*headings, text]))
            headings = []
    return tuple(steps)


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise NotARecipe("a part of the reply isn't an object")
    return value


def _get[T](holder: object, field: str, kind: type[T]) -> T:
    value = _object(holder).get(field)
    if not isinstance(value, kind):
        raise NotARecipe(f"{field} isn't as Mealie gives it")
    return value
