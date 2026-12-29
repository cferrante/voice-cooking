"""Recipes as data, and the one recipe built in for the first milestone (decision 007)."""

import re
import unicodedata
from dataclasses import dataclass, field

# Words that give an amount or join others. Alone they name no ingredient, though lines hold them.
_NO_INGREDIENT = frozenset(
    "a an and as at for from in of on or the to with needed optional serving taste "
    "cup tablespoon tbsp teaspoon tsp pound lb ounce oz gram g kilogram kg milliliter ml liter l "
    "pint quart gallon pinch dash handful bunch package can jar piece".split()
)
# Words that say what an ingredient is like, and never which one it is: "skinless, boneless chicken thighs".
_DESCRIBES = frozenset(
    "boneless skinless large medium small thick thin fresh frozen dried ripe raw cooked hot warm cold "
    "peeled chopped diced sliced minced grated".split()
)
_IN_BRACKETS = re.compile(r"\([^)]*\)")
# Where a question goes on after the ingredient: "chicken can I use", "chicken goes in".
_GOES_ON = re.compile(r"\b(?:do|does|did|can|could|should|would|will|is|are|go|goes)\b")


def _words(text: str) -> list[str]:
    """The words of `text` as they are heard: lower case, with no accents or punctuation."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    return re.findall(r"[^\W_]+", plain.lower())


def _forms(word: str) -> set[str]:
    """`word`, and what it may be the plural of, by spelling alone: "leaves" gives "leaf"."""
    forms = {word}
    if word.endswith("s") and not word.endswith("ss"):
        forms.add(word[:-1])
    if word.endswith("es"):
        forms.add(word[:-2])
    if word.endswith("ies"):
        forms.add(word[:-3] + "y")
    if word.endswith("ves"):
        forms |= {word[:-3] + "f", word[:-3] + "fe"}
    return forms


def _same(one: str, other: str) -> bool:
    """Whether two words are the same, singular or plural; never a closest match (decision 005)."""
    return not _forms(one).isdisjoint(_forms(other))


def _holds(words: list[str], phrase: list[str]) -> bool:
    """Whether `phrase` stands in `words`, whole and together."""
    size = len(phrase)
    return size > 0 and any(
        all(map(_same, words[start : start + size], phrase, strict=True)) for start in range(len(words) - size + 1)
    )


def _can_name(word: str) -> bool:
    return not word[0].isdigit() and _forms(word).isdisjoint(_NO_INGREDIENT)


@dataclass(frozen=True)
class Ingredient:
    line: str  # the ingredient as the recipe's list gives it: "4 large eggs"
    name: str | None = None  # its name, where the recipe's source holds one: "egg"

    def is_named(self, asked: list[str]) -> bool:
        name = _words(self.name or "")
        return len(name) == len(asked) and _holds(name, asked)

    def marks(self) -> list[list[str]]:
        """The words that show that a question is about this ingredient: its name or, with none, the
        last word that can name it in the first part of its line that has one. "2 cups hot cooked
        rice" and "2 cups rice, cooked" give "rice", so that "How hot is it outside?" isn't answered
        (decision 037)."""
        if self.name:
            return [_words(self.name)]
        parts = (
            [w for w in _words(part) if _can_name(w) and w not in _DESCRIBES]
            for part in _IN_BRACKETS.sub(" ", self.line).split(",")
        )
        return [part[-1:] for part in parts if part][:1]


@dataclass(frozen=True)
class Recipe:
    title: str
    ingredients: tuple[Ingredient, ...]
    steps: tuple[str, ...]
    id: str | None = field(default=None, compare=False)  # Mealie's own for it; None for the built-in one

    def names(self) -> tuple[str, ...]:
        """What the cook may call each ingredient, with no amounts, for the speech model to expect
        (decision 039): the words of its name or, with none, of its line, that can name one."""
        called = (i.name or _IN_BRACKETS.sub(" ", i.line) for i in self.ingredients)
        names = (" ".join(filter(_can_name, _words(text))) for text in called)
        return tuple(dict.fromkeys(name for name in names if name))

    def find(self, asked: str) -> tuple[Ingredient, ...]:
        """The ingredients the cook's words name: those with exactly that name, or else every one
        whose line holds the words, whole and together (decision 037)."""
        words = _words(asked)
        if not any(map(_can_name, words)):
            return ()
        named = tuple(i for i in self.ingredients if i.is_named(words))
        return named or tuple(i for i in self.ingredients if _holds(_words(i.line), words))

    def names_ingredient(self, text: str) -> bool:
        """Whether `text` names a listed ingredient anywhere: a question about one is the cook's."""
        words = _words(text)
        return any(_holds(words, mark) for ingredient in self.ingredients for mark in ingredient.marks())

    def lists_part_of(self, asked: str) -> bool:
        """Whether what a "how much" asks about is listed, though the whole of it isn't: "chicken can
        I use", "peanut butter". The cook isn't told that it's missing (decision 028)."""
        return self.names_ingredient(asked) or bool(self.find(_GOES_ON.split(asked)[0]))


SCRAMBLED_EGGS = Recipe(
    title="Soft scrambled eggs",
    ingredients=(
        Ingredient("4 large eggs"),
        Ingredient("3 tablespoons whole milk"),
        Ingredient("2 tablespoons butter"),
        Ingredient("1/4 teaspoon salt"),
        Ingredient("a pinch of black pepper"),
        Ingredient("1 tablespoon chopped chives"),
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
