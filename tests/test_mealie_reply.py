"""Mealie's reply turned into a recipe (step 008, AC 3, 12, 22). The replies are written here, with the
fields that Mealie v3.32.0 gives; none is copied from Mealie or a website."""

import time
from typing import Any

import pytest

from cooking.commands import respond
from cooking.recipe import SCRAMBLED_EGGS, Ingredient
from cooking.session import NOT_FOUND_REPLY, Session
from mealie.reply import NoSteps, NotARecipe, recipe_from


def ingredient(display: str, food: str | None = None) -> dict[str, Any]:
    named = None if food is None else {"id": "0", "name": food, "pluralName": None}
    return {"quantity": 0.0, "unit": None, "food": named, "note": display, "display": display, "originalText": None}


def step(text: str, title: str | None = "") -> dict[str, Any]:
    return {"id": "0", "title": title, "summary": "", "text": text, "ingredientReferences": []}


def reply(*steps: dict[str, Any], ingredients: tuple[dict[str, Any], ...] = (), name: str = "Soup") -> dict[str, Any]:
    return {"id": "0", "slug": "soup", "name": name, "recipeIngredient": [*ingredients], "recipeInstructions": [*steps]}


def said(text: str) -> str:
    """The one step a recipe with `text` as its step has."""
    (only,) = recipe_from(reply(step(text))).steps
    return only


def test_the_eggs_from_mealie_are_the_built_in_eggs() -> None:  # AC 3
    eggs = recipe_from(
        reply(
            *map(step, SCRAMBLED_EGGS.steps),
            ingredients=tuple(ingredient(i.line) for i in SCRAMBLED_EGGS.ingredients),
            name=SCRAMBLED_EGGS.title,
        )
    )
    assert eggs == SCRAMBLED_EGGS
    ours, theirs = Session(SCRAMBLED_EGGS), Session(eggs)
    assert ours.start() == theirs.start()
    for line in ("next", "how much salt", "how many eggs", "start the timer", "repeat", "back", "how much flour"):
        assert respond(ours, line, now_ns=0) == respond(theirs, line, now_ns=0)


def test_an_ingredient_keeps_its_line_and_its_name() -> None:  # AC 5, AC 6
    found = recipe_from(reply(step("Mix."), ingredients=(ingredient("6 cloves garlic", "garlic"), ingredient("1 egg"))))
    assert found.ingredients == (Ingredient("6 cloves garlic", name="garlic"), Ingredient("1 egg"))


def test_the_line_is_what_is_read_never_the_number() -> None:  # AC 8
    salt = ingredient("salt and pepper to taste") | {"quantity": 0.0}
    session = Session(recipe_from(reply(step("Mix."), ingredients=(salt,))))
    assert respond(session, "how much salt", now_ns=0).text == "The ingredient list says: salt and pepper to taste."


def test_an_ingredient_line_loses_its_symbols_and_an_empty_one_is_left_out() -> None:  # AC 12
    lines = (
        "**2 cups** flour",
        "1 egg, [free range](https://eggs.example)",
        "",
        "3 &frac12; oz <b>butter</b>",
        "½ lemon",
    )
    found = recipe_from(reply(step("Mix."), ingredients=tuple(map(ingredient, lines))))
    assert [i.line for i in found.ingredients] == ["2 cups flour", "1 egg, free range", "3 ½ oz butter", "½ lemon"]


def test_a_recipe_with_no_ingredients_is_a_recipe() -> None:  # AC 22
    session = Session(recipe_from(reply(step("Boil the water."))))
    assert session.start().text == "Soup. Step 1 of 1: Boil the water."
    assert respond(session, "how much water", now_ns=0).text == NOT_FOUND_REPLY


@pytest.mark.parametrize(
    ("written", "words"),
    [
        ("Mix **well** and *gently*.", "Mix well and gently."),
        ("Mix __well__ and _gently_, then ~~rest~~ `chill`.", "Mix well and gently, then rest chill."),
        ("Mix ***very* well**, _**now**_.", "Mix very well, now."),
        ("Mix *it.", "Mix it."),
        ("## Sauce\nMix it.", "Sauce. Mix it."),
        ("Use [this pan](https://pans.example/a_b_c).", "Use this pan."),
        ("![A photo](https://pans.example/p.jpg)Mix it.", "Mix it."),
        ("Mix it. https://pans.example/x", "Mix it."),
        ("- Peel the carrots\n- Chop the onion\n", "Peel the carrots. Chop the onion"),
        ("1. Peel the carrots.\n2. Chop the onion.", "Peel the carrots. Chop the onion."),
        ("> Rest it.", "Rest it."),
        ("Mix the flour\nand the milk.", "Mix the flour and the milk."),  # one sentence on two lines
        ("Mix it\n\nRest it", "Mix it. Rest it"),
        ("Mix it.\n\n---\n\nRest it.", "Mix it. Rest it."),
        ("<p>Mix it</p><p>Rest it for 5&nbsp;minutes</p>", "Mix it. Rest it for 5 minutes"),
        ("Mix it.<br/>Rest <b>it</b>.", "Mix it. Rest it."),
        ("Bake at 350&deg;F &amp; rest.", "Bake at 350°F & rest."),
        ("Mix it.<script>alert(1)</script><!-- note -->", "Mix it."),
        ("Mix  it\t well.\r\n", "Mix it well."),
        ("Season with salt\\*.", "Season with salt."),
        ("Mix\x1b[31m it\u200b.\x07", "Mix[31m it."),  # nothing that could drive a terminal
    ],
)
def test_only_the_words_of_a_step_are_kept(written: str, words: str) -> None:  # AC 12
    assert said(written) == words


@pytest.mark.parametrize(
    "text",
    [
        "Heat to 350°F, then simmer for 2-3 minutes.",
        "Use a 9x13-inch pan (or 2 * 8-inch pans).",
        "Cook until < 5 minutes are left & it's > half done.",
        "Set the file_name_here aside.",
        "Add 1/2 cup - no more - of milk [optional].",
        "Mix the #1 flour with 2 eggs.",
        "Rest it ~5 minutes in a 9*13 pan.",
    ],
)
def test_plain_words_stay_as_they_are(text: str) -> None:  # AC 12
    assert said(text) == text


@pytest.mark.parametrize("piece", ["*a ", "**a ", "_a ", "`a ", "[", "[a](b ", "<", "<a ", "<!", "- a\n"])
def test_a_long_messy_step_is_read_quickly(piece: str) -> None:  # AC 20
    started = time.perf_counter()
    recipe_from(reply(step(f"Mix it. {piece * 5_000}")))
    assert time.perf_counter() - started < 0.5


def test_a_heading_is_said_before_its_first_step_only() -> None:  # AC 12
    found = recipe_from(
        reply(step("Mix it.", "For the **sauce**"), step("Rest it.", None), step("Fry it.", "The fish:"))
    )
    assert found.steps == ("For the sauce. Mix it.", "Rest it.", "The fish: Fry it.")


@pytest.mark.parametrize("nothing", ["", "  \n", "<p></p>", "**  **", "---"])
def test_an_empty_step_isnt_counted_and_its_heading_goes_to_the_next(nothing: str) -> None:  # AC 12
    found = recipe_from(reply(step("Mix it."), step(nothing, "Sauce"), step("Stir it.")))
    assert found.steps == ("Mix it.", "Sauce. Stir it.")


@pytest.mark.parametrize("steps", [(), (step(""),), (step("", "Sauce"),)])
def test_a_recipe_with_no_steps_is_refused(steps: tuple[dict[str, Any], ...]) -> None:  # AC 21
    with pytest.raises(NoSteps):
        recipe_from(reply(*steps))


@pytest.mark.parametrize(
    "other",
    [
        None,
        [],
        "soup",
        {},
        {"detail": "Not found"},
        reply(step("Mix.")) | {"id": None},
        reply(step("Mix.")) | {"name": None},
        reply(step("Mix.")) | {"recipeInstructions": "Mix."},
        reply(step("Mix.")) | {"recipeIngredient": {}},
        reply() | {"recipeInstructions": [{"text": 5}]},
        reply() | {"recipeInstructions": ["Mix."]},
        reply(step("Mix.") | {"title": 5}),
        reply(step("Mix.")) | {"recipeIngredient": [{"display": None}]},
        reply(step("Mix.")) | {"recipeIngredient": [ingredient("1 egg") | {"food": "egg"}]},
    ],
)
def test_a_reply_that_isnt_a_recipe_is_refused(other: object) -> None:  # AC 20
    with pytest.raises(NotARecipe):
        recipe_from(other)
