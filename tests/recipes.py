"""Recipes written for the tests, in the two forms Mealie gives: lines only, and lines with names."""

from cooking.recipe import Ingredient, Recipe

STEPS = ("Cook the rice.", "Stir in everything else.")

# As a recipe is just after an import: a line of text for each ingredient, and no names.
LINES_ONLY = Recipe(
    title="Rice bowl",
    ingredients=(
        Ingredient("1 ½ pounds skinless, boneless chicken thighs"),
        Ingredient("2 tablespoons olive oil"),
        Ingredient("2 tablespoons dried minced onion"),
        Ingredient("1 cup reduced-sodium chicken broth"),
        Ingredient("2 cups hot cooked rice"),
        Ingredient("3 bay leaves"),
        Ingredient("1 cup cherries, pitted"),
        Ingredient("1 jalapeño"),
        Ingredient("1/2 cup walnuts (optional)"),
        Ingredient("2 green onions, sliced"),
        Ingredient("salt and pepper to taste"),
    ),
    steps=STEPS,
)

WITH_NAMES = Recipe(
    title="Garlic mushrooms",
    ingredients=(
        Ingredient("1 teaspoon garlic powder", name="garlic powder"),
        Ingredient("6 cloves garlic", name="garlic"),
        Ingredient("salt and pepper to taste", name="salt"),
        Ingredient("2 cups mushroom sliced", name="mushroom"),
        Ingredient("1 cup chicken stock", name="chicken stock"),
    ),
    steps=STEPS,
)
