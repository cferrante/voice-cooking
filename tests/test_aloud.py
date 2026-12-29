"""Amounts spoken as a person says them (step 008, AC 11). Whole numbers stay as digits, which a
voice already reads as words: "2 to 3 minutes"."""

import pytest

from cooking.aloud import aloud
from cooking.recipe import SCRAMBLED_EGGS


@pytest.mark.parametrize(
    ("written", "said"),
    [
        # The same fraction in each way it is written.
        ("1/3 cup milk", "one third of a cup milk"),
        ("⅓ cup milk", "one third of a cup milk"),
        ("1⁄3 cup milk", "one third of a cup milk"),
        ("³/₄ cup milk", "three quarters of a cup milk"),
        ("³⁄₄ cup milk", "three quarters of a cup milk"),
        # A half, and a unit that takes "an" or is written as a plural.
        ("1/2 teaspoon salt", "half a teaspoon salt"),
        ("1/4 teaspoon salt", "one quarter of a teaspoon salt"),
        ("½ ounce yeast", "half an ounce yeast"),
        ("Simmer for 3/4 hour.", "Simmer for three quarters of an hour."),
        ("3/4 cups flour", "three quarters of a cup flour"),
        ("⅛ tsp. cloves", "one eighth of a tsp. cloves"),
        # With no unit after it.
        ("1/2 of the butter", "half of the butter"),
        ("Fill the pan 2/3 full.", "Fill the pan two thirds full."),
        ("Reduce by 1/2.", "Reduce by half."),
        # After "the" or "remaining", and before "inch", a person leaves out "of a".
        ("Add the remaining 1/2 cup milk.", "Add the remaining half cup milk."),
        ("Add the 3/4 cup milk.", "Add the three quarter cup milk."),
        ("Add the 2/4 cup milk.", "Add the two quarters cup milk."),
        ("Cut into 1/2-inch pieces.", "Cut into half-inch pieces."),
        ("Roll it 1/4 inch thick.", "Roll it quarter inch thick."),
    ],
)
def test_a_fraction_is_said_in_words(written: str, said: str) -> None:  # AC 11
    assert aloud(written) == said


@pytest.mark.parametrize(
    ("written", "said"),
    [
        ("1 ½ pounds chicken", "1 and a half pounds chicken"),
        ("1½ pounds chicken", "1 and a half pounds chicken"),
        ("1 1/2 pounds chicken", "1 and a half pounds chicken"),
        ("1-1/2 pounds chicken", "1 and a half pounds chicken"),
        ("1 and 1/2 pounds chicken", "1 and a half pounds chicken"),
        ("2 ¼ cups flour", "2 and a quarter cups flour"),
        ("2 2/3 cups flour", "2 and two thirds cups flour"),
        ("Cut into 1 1/2-inch pieces.", "Cut into 1 and a half-inch pieces."),
    ],
)
def test_a_whole_number_and_a_fraction_are_joined_by_and(written: str, said: str) -> None:  # AC 11
    assert aloud(written) == said


@pytest.mark.parametrize(
    ("written", "said"),
    [
        ("0.5 teaspoon salt", "half a teaspoon salt"),
        (".5 teaspoon salt", "half a teaspoon salt"),
        ("0.50 teaspoon salt", "half a teaspoon salt"),
        ("0.25 cup milk", "one quarter of a cup milk"),
        ("0.75 cup milk", "three quarters of a cup milk"),
        ("1.5 cups milk", "1 and a half cups milk"),
        ("1 (14.5 ounce) can tomatoes", "1 (14 and a half ounce) can tomatoes"),
    ],
)
def test_a_decimal_that_is_exactly_a_fraction_is_said_as_one(written: str, said: str) -> None:  # AC 11
    assert aloud(written) == said


@pytest.mark.parametrize(
    ("written", "said"),
    [
        ("Cook for 2-3 minutes.", "Cook for 2 to 3 minutes."),
        ("Cook for 2–3 minutes.", "Cook for 2 to 3 minutes."),
        ("Cook for 2 - 3 minutes.", "Cook for 2 to 3 minutes."),
        ("Heat to 350-375°F.", "Heat to 350 to 375°F."),
        ("1/4-1/2 teaspoon salt", "one quarter to half a teaspoon salt"),
        ("1/2-1 cup milk", "half to 1 cup milk"),
        ("1-1 1/2 cups milk", "1 to 1 and a half cups milk"),
        ("1½–2 cups milk", "1 and a half to 2 cups milk"),
        ("1/2 to 3/4 cup milk", "half to three quarters of a cup milk"),
    ],
)
def test_a_range_is_said_with_to(written: str, said: str) -> None:  # AC 11
    assert aloud(written) == said


@pytest.mark.parametrize(
    "text",
    [
        "Heat the oven to 350°F.",
        "Heat it to 37.5°C.",
        "a 12-inch skillet",
        "a 9x13-inch pan",
        "2 to 3 minutes",
        "1,000 grams flour",
        "0.33 cup milk",  # not exactly a third, so the recipe's own number is said
        "2.55 pounds beef",
        "milk, 2.5% fat",
        "half-and-half",
        "salt and/or pepper",
        "open 24/7",
        "from 1/2/2026",
        "call 555-0100-22",
        "a 3-2-1 mix",
        "a 1-2-3 mix",
        "a lemon at $1.50",
        "a 10-5 split",
        "Step 2 of 6: Melt the butter in a nonstick pan over medium-low heat until it foams.",
    ],
)
def test_other_text_stays_as_it_is(text: str) -> None:  # AC 11
    assert aloud(text) == text


def test_only_the_salt_changes_in_the_built_in_recipe() -> None:  # AC 11
    lines = [i.line for i in SCRAMBLED_EGGS.ingredients] + list(SCRAMBLED_EGGS.steps)
    assert [aloud(line) for line in lines if aloud(line) != line] == ["one quarter of a teaspoon salt"]
