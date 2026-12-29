"""Amounts spoken as a person says them (step 008, AC 11). Whole numbers stay as digits, which a
voice already reads as words: "2 to 3 minutes"."""

from pathlib import Path

import pytest

from cooking.aloud import SHORT_UNITS, aloud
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
        ("⅛ tsp. cloves", "one eighth of a teaspoon cloves"),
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
    ("written", "said"),
    [
        ("1 tsp salt", "1 teaspoon salt"),
        ("2 tsp salt", "2 teaspoons salt"),
        ("2 tsps. salt", "2 teaspoons salt"),
        ("2 Tbsp oil", "2 tablespoons oil"),
        ("2 tbs oil", "2 tablespoons oil"),
        ("1 lb beef", "1 pound beef"),
        ("2 lb. 3 oz. beef", "2 pounds 3 ounces beef"),
        ("2 lbs beef", "2 pounds beef"),
        ("8 oz. cheese", "8 ounces cheese"),
        ("8 fl oz milk", "8 fluid ounces milk"),
        ("200g flour", "200 grams flour"),
        ("1,000 g flour", "1,000 grams flour"),
        ("2 kg potatoes", "2 kilograms potatoes"),
        ("500 mL water", "500 milliliters water"),
        ("2 dl milk", "2 deciliters milk"),
        ("2 cl rum", "2 centiliters rum"),
        ("1 L stock", "1 liter stock"),
        ("2 pt milk", "2 pints milk"),
        ("2 qt stock", "2 quarts stock"),
        ("2 pkg yeast", "2 packages yeast"),
        ("Rest it 5 min.", "Rest it 5 minutes."),
        ("Chill for 2 hrs", "Chill for 2 hours"),
        ("Stir for 30 sec", "Stir for 30 seconds"),
        ("2 cm thick", "2 centimeters thick"),
        # With each kind of amount before it.
        ("1/2 lb beef", "half a pound beef"),
        ("1 ½ lb beef", "1 and a half pounds beef"),
        ("0.5 oz yeast", "half an ounce yeast"),
        ("1.2 kg beef", "1.2 kilograms beef"),
        ("2-3 tbsp oil", "2 to 3 tablespoons oil"),
        ("Simmer for 1/2 hr.", "Simmer for half an hour."),
        # Two units side by side, and a size, which a person says in the singular.
        ("400g/14oz tomatoes", "400 grams/14 ounces tomatoes"),
        ("1 (14.5 oz) can tomatoes", "1 (14 and a half ounce) can tomatoes"),
        ("1 cup (8 oz) milk", "1 cup (8 ounces) milk"),
        ("2 x 400g tins tomatoes", "2 x 400 gram tins tomatoes"),
        ("an 8-oz package", "an 8-ounce package"),
        ("a 2-lb roast", "a 2-pound roast"),
        ("1,000-1,200 g flour", "1,000 to 1,200 grams flour"),
        ("Add 1 tsp. Stir.", "Add 1 teaspoon. Stir."),
    ],
)
def test_a_short_unit_after_a_number_is_said_in_full(written: str, said: str) -> None:  # AC 11
    assert aloud(written) == said


@pytest.mark.parametrize(
    "text",
    [
        "a few g of salt",  # no number before it
        "Put 1 in the pan.",
        "Serve 2 later.",
        "Roll out 3 large rounds.",
        "vitamin B12 g",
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
        "a lemon at £2.50",
        "a lemon at €0.50",
        "Heat it to 62.5C.",
        "Heat it to 62.5 C.",
        "a 1/2in piece",  # a unit the rules don't know, with no space: "halfin" is no word
        "a 2.5in piece",
        "1½c milk",
        "1/3rd cup milk",
        "a 10-5 split",
        "Step 2 of 6: Melt the butter in a nonstick pan over medium-low heat until it foams.",
    ],
)
def test_other_text_stays_as_it_is(text: str) -> None:  # AC 11
    assert aloud(text) == text


def test_only_the_salt_changes_in_the_built_in_recipe() -> None:  # AC 11
    lines = [i.line for i in SCRAMBLED_EGGS.ingredients] + list(SCRAMBLED_EGGS.steps)
    assert [aloud(line) for line in lines if aloud(line) != line] == ["one quarter of a teaspoon salt"]


PAGE = Path(__file__).parents[1] / "docs" / "spoken-amounts.md"


def rows(heading: str) -> list[list[str]]:
    """The cells of each table row in a section of the page, without the header."""
    section = PAGE.read_text(encoding="utf-8").split(f"\n## {heading}\n")[1].split("\n## ")[0]
    lines = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip().strip("`") for cell in line.strip("|").split("|")] for line in lines[2:]]


def test_the_page_lists_every_short_unit_once() -> None:  # AC 11
    assert sorted(unit for unit, *_ in rows("Short units")) == sorted(SHORT_UNITS)


@pytest.mark.parametrize("heading", ["Amounts", "Short units"])
def test_each_example_on_the_page_is_what_is_said(heading: str) -> None:  # AC 11
    examples = rows(heading)
    assert examples
    assert [aloud(written) for _, written, _ in examples] == [heard for *_, heard in examples]


def test_what_the_page_says_is_left_alone_is() -> None:  # AC 11
    examples = [written for _, written, _ in rows("Left as written")]
    assert examples and [aloud(written) for written in examples] == examples
