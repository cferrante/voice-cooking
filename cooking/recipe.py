"""Recipes as data, and the one recipe built in for the first milestone (decision 007)."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Ingredient:
    name: str  # what the cook asks for, singular: "egg"
    line: str  # the ingredient line as the recipe gives it: "4 large eggs"
    aliases: tuple[str, ...] = field(default=())  # other exact names the cook may use: "pepper"


@dataclass(frozen=True)
class Recipe:
    title: str
    ingredients: tuple[Ingredient, ...]
    steps: tuple[str, ...]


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
