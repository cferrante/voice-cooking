"""A step's length read from its text by fixed rules (decisions 023 and 045): AC 1 of step 003, and
AC 23 and 24 of step 009."""

import pytest

from cooking.recipe import SCRAMBLED_EGGS
from cooking.timer import Length, length_in


def test_built_in_steps_give_their_lengths() -> None:  # AC 1
    lengths = [length_in(step) for step in SCRAMBLED_EGGS.steps]
    assert lengths == [
        None,
        None,
        Length(seconds=20, said="20 seconds"),
        None,
        Length(seconds=120, said="2 to 3 minutes"),
        None,
    ]


@pytest.mark.parametrize(
    ("text", "seconds", "said"),
    [
        ("Rest for 1 minute.", 60, "1 minute"),
        ("Simmer 45 seconds", 45, "45 seconds"),
        ("Bake for 1 hour, then cool.", 3600, "1 hour"),
        ("Boil 2-3 minutes", 120, "2-3 minutes"),
        ("Boil 8–10 minutes", 480, "8–10 minutes"),
        ("Boil 2—3 minutes", 120, "2—3 minutes"),
        ("Fry 2 or 3 minutes", 120, "2 or 3 minutes"),
        ("Leave it 10 Minutes", 600, "10 Minutes"),
        ("Cook 5 minutes, then 2 minutes more", 300, "5 minutes"),  # the first counts
    ],
)
def test_forms_of_a_length(text: str, seconds: int, said: str) -> None:  # AC 1
    assert length_in(text) == Length(seconds=seconds, said=said)


@pytest.mark.parametrize(
    "text",
    [
        "Crack 4 large eggs into a bowl.",  # a number with no unit after it
        "Heat the oven to 200 degrees.",
        "Cook until golden, a few minutes.",  # no number
        "Cook for two minutes.",  # lengths in words wait for a recipe that needs them
        "Bake 1 hour 20 minutes.",  # compound: the first part alone would be wrong
        "Bake 1 hour, 20 minutes.",  # the same, with a comma
        "Simmer 1,5 hours.",  # its last digits alone would be wrong
        "Simmer 1-1/2 hours.",  # one and a half, or a range: it can't be told (step 009, AC 24)
        "Simmer 1-½ hours.",
        "Simmer 1-1/2 to 2 hours.",
        "Rest for 1/0 hour.",
        "Rest for 0 minutes.",
        "Blend for 0.0001 seconds.",  # not a whole number of seconds
        # A whole number joined to a fraction by more than a space: the fraction alone would be wrong.
        "Bake 1 & 1/2 hours.",
        "Bake 1 + ½ hours.",
        "Bake 1 plus 1/2 hours.",
        "Bake 1 and a 1/2 hours.",
        "Bake one 1/2 hour.",
        "Bake two ½ hours.",
        # A range whose shorter end can't be read: the longer end alone could overcook.
        "Simmer 1 ³/₄ to 2 hours.",
        "Cook between 5 and 10 minutes.",
        "Cook one to 2 minutes.",
        "",
    ],
)
def test_no_length(text: str) -> None:  # AC 1
    assert length_in(text) is None


@pytest.mark.parametrize(
    ("said", "minutes"),
    [
        ("1 to 1 ½ hours", 60),
        ("1½ hours", 90),
        ("1 ½ hours", 90),
        ("1 1/2 hours", 90),
        ("1.5 hours", 90),
        ("1½ to 2 hours", 90),
        ("½ hour", 30),
        ("1/2 hour", 30),
        ("2 1/2 to 3 hours", 150),
        ("2 1/2-3 minutes", 2.5),
        ("1½–2 minutes", 1.5),
        ("1.5 to 2 hours", 90),
        ("½ to 1 hour", 30),
        ("1 3/4 hours", 105),
        ("1⁄2 hour", 30),  # with the fraction slash, U+2044
        ("1 1⁄2 hours", 90),
        ("1 1⁄2 to 2 hours", 90),
    ],
)
def test_a_fraction_is_read_whole(said: str, minutes: float) -> None:  # Step 009, AC 23
    text = f"Simmer, uncovered, until reduced by half, {said}. Season to taste."
    assert length_in(text) == Length(seconds=round(minutes * 60), said=said)
