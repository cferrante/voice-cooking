"""Recipes as data, and the one recipe built in for the first milestone (decision 007)."""

import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Ingredient:
    name: str  # what the cook asks for, singular: "egg"
    line: str  # the ingredient line as the recipe gives it: "4 large eggs"
    aliases: tuple[str, ...] = field(default=())  # other exact names the cook may use: "pepper"

    def called(self, asked: str) -> bool:
        """True when the cook's words name this ingredient exactly, singular or plural; never a
        closest match (decision 005)."""
        return asked in self._forms()

    def named_in(self, text: str) -> bool:
        """True when `text`, in lower case, holds this ingredient's name as whole words."""
        return any(re.search(rf"\b{re.escape(form)}\b", text) for form in self._forms())

    def _forms(self) -> tuple[str, ...]:
        return tuple(name + ending for name in (self.name, *self.aliases) for ending in ("", "s", "es"))


@dataclass(frozen=True)
class Recipe:
    title: str
    ingredients: tuple[Ingredient, ...]
    steps: tuple[str, ...]

    def ingredient(self, asked: str) -> Ingredient | None:
        """The ingredient the cook's words name exactly, if the recipe lists it."""
        return next((ingredient for ingredient in self.ingredients if ingredient.called(asked)), None)

    def names_ingredient(self, text: str) -> bool:
        return any(ingredient.named_in(text) for ingredient in self.ingredients)


SCRAMBLED_EGGS = Recipe(
    title="Soft scrambled eggs",
    ingredients=(
        Ingredient("egg", "4 large eggs"),
        Ingredient("milk", "3 tablespoons whole milk"),
        Ingredient("butter", "2 tablespoons butter"),
        Ingredient("salt", "1/4 teaspoon salt"),
        Ingredient("black pepper", "a pinch of black pepper", aliases=("pepper",)),
        Ingredient("chive", "1 tablespoon chopped chives"),
    ),
    steps=(
        "Crack the eggs into a bowl, add the milk, salt and pepper, and whisk until no streaks of white remain.",
        "Melt the butter in a nonstick pan over medium-low heat until it foams.",
        "Pour in the eggs and leave them for 20 seconds, until the edges begin to set.",
        "Push the eggs slowly from the edge to the centre with a spatula, making large soft curds.",
        "Keep folding for 2 to 3 minutes, and take the pan off the heat while the eggs still look slightly wet.",
        "Sprinkle with the chives and serve straight away.",
    ),
)
