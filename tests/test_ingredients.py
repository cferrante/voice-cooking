"""How an ingredient is found, and what the reply says: AC 5-10 and 17 of step 008 (decisions 037 and 038)."""

import pytest

from cooking.commands import respond
from cooking.recipe import Ingredient, Recipe
from cooking.session import NOT_FOUND_REPLY, NOT_UNDERSTOOD_REPLY, Reply, Session
from tests.recipes import LINES_ONLY, WITH_NAMES
from tests.test_questions import BACKGROUND


def ask(recipe: Recipe, said: str) -> Reply:
    return respond(Session(recipe), said, now_ns=0)


@pytest.mark.parametrize(
    ("asked", "line"),
    [
        ("olive oil", "2 tablespoons olive oil"),
        ("oil", "2 tablespoons olive oil"),
        ("rice", "2 cups hot cooked rice"),
        ("chicken thighs", "1 ½ pounds skinless, boneless chicken thighs"),
        ("skinless boneless chicken", "1 ½ pounds skinless, boneless chicken thighs"),  # a comma isn't heard
        ("reduced sodium chicken broth", "1 cup reduced-sodium chicken broth"),  # nor is a hyphen
        ("jalapeno", "1 jalapeño"),  # speech-to-text may leave the accent out
    ],
)
def test_a_line_with_no_name_is_found_by_its_words(asked: str, line: str) -> None:  # AC 5
    reply = ask(LINES_ONLY, f"How much {asked}?")
    assert (reply.action, reply.text) == ("how_much", f"The ingredient list says: {line}.")
    assert reply.source == line


@pytest.mark.parametrize(
    ("asked", "line"),
    [
        ("bay leaf", "3 bay leaves"),
        ("bay leaves", "3 bay leaves"),
        ("cherry", "1 cup cherries, pitted"),
        ("cherries", "1 cup cherries, pitted"),
        ("walnut", "1/2 cup walnuts (optional)"),
        ("jalapeños", "1 jalapeño"),
    ],
)
def test_singular_and_plural_find_the_same_line(asked: str, line: str) -> None:  # AC 5
    assert ask(LINES_ONLY, f"How much {asked}?").source == line


def test_an_exact_name_comes_before_a_line_that_mentions_it() -> None:  # AC 6
    assert ask(WITH_NAMES, "How much garlic?").text == "The ingredient list says: 6 cloves garlic."
    assert ask(WITH_NAMES, "How much garlic powder?").source == "1 teaspoon garlic powder"


def test_with_names_the_rest_of_a_line_is_still_searched() -> None:  # AC 6
    assert ask(WITH_NAMES, "How much pepper?").source == "salt and pepper to taste"
    assert ask(WITH_NAMES, "How much mushrooms?").source == "2 cups mushroom sliced"


@pytest.mark.parametrize("ending", ["", " do I need", " do I use", " do I add", " do I put in"])
@pytest.mark.parametrize("opening", ["How much", "How many"])
@pytest.mark.parametrize(("asked", "line"), [("olive oil", "2 tablespoons olive oil"), ("bay leaves", "3 bay leaves")])
def test_each_of_the_ten_forms_gets_the_line(opening: str, asked: str, ending: str, line: str) -> None:  # AC 9
    assert ask(LINES_ONLY, f"{opening} {asked}{ending}?").source == line


@pytest.mark.parametrize(
    "said",
    [
        *("How much rice is left in the fridge?", "How much rice do I like?", "How much rice do I need to buy?"),
        *("How much rice do you use?", "What amount of rice do I need?"),
    ],
)
def test_no_other_form_gets_a_line(said: str) -> None:  # AC 9, decision 038
    # The recipe can't answer these, so a line read out would be a wrong answer.
    assert ask(LINES_ONLY, said).action == "not_understood"


@pytest.mark.parametrize(
    ("said", "action"),
    [
        *(("How many people?", "not_found"), ("How many people are coming tonight?", "unknown")),
        *(("How many minutes do I cook it?", "not_understood"), ("How many steps?", "unknown")),
    ],
)
def test_a_how_many_that_names_no_ingredient_gets_no_line(said: str, action: str) -> None:  # AC 9, decision 038
    assert ask(LINES_ONLY, said).action == action


@pytest.mark.parametrize("asked", ["onion", "onions"])
def test_every_line_that_matches_is_read_out_in_order(asked: str) -> None:  # AC 7
    reply = ask(LINES_ONLY, f"How much {asked}?")
    assert reply.text == "The ingredient list says: 2 tablespoons dried minced onion; and 2 green onions, sliced."


@pytest.mark.parametrize("recipe", [LINES_ONLY, WITH_NAMES])
def test_a_line_with_no_amount_is_read_as_it_is(recipe: Recipe) -> None:  # AC 8
    assert ask(recipe, "How much salt?").text == "The ingredient list says: salt and pepper to taste."


@pytest.mark.parametrize("asked", ["butter", "ric", "bone", "red wine"])
def test_what_no_line_holds_is_not_found(asked: str) -> None:  # AC 10
    reply = ask(LINES_ONLY, f"How much {asked}?")
    assert (reply.action, reply.text, reply.source) == ("not_found", NOT_FOUND_REPLY, None)


@pytest.mark.parametrize("asked", ["cup", "tablespoons", "2", "and", "to taste", "2 cups"])
def test_an_amount_alone_names_no_ingredient(asked: str) -> None:  # AC 10
    # Their words are in the lines, but a line read out for them would answer nothing the cook asked.
    assert ask(LINES_ONLY, f"How much {asked}?").action != "how_much"


@pytest.mark.parametrize("said", ["How much chicken can I use?", "How much chicken goes in?", "How much brown rice?"])
def test_a_listed_ingredient_is_never_said_to_be_missing(said: str) -> None:  # AC 10, decision 028
    reply = ask(LINES_ONLY, said)
    assert (reply.action, reply.text) == ("not_understood", NOT_UNDERSTOOD_REPLY)


@pytest.mark.parametrize("recipe", [LINES_ONLY, WITH_NAMES])
def test_background_speech_gets_no_more_replies_than_with_the_built_in_recipe(recipe: Recipe) -> None:  # AC 17
    answered = [said for said in BACKGROUND if ask(recipe, said).action != "unknown"]
    assert len(answered) <= 5, answered


@pytest.mark.parametrize(
    "said",
    ["How hot is it outside?", "Is dinner cooked?", "How does it taste?", "What cup is that?", "Is it optional?"],
)
def test_a_describing_word_does_not_make_a_question_the_cooks(said: str) -> None:  # AC 17
    assert ask(LINES_ONLY, said).action == "unknown"


@pytest.mark.parametrize(
    ("line", "said"),
    [
        ("2 cups rice, cooked", "Is dinner cooked?"),
        ("1 cup water, hot", "How hot is it outside?"),
        ("3 tablespoons butter, at room temperature", "What is the temperature outside?"),
        ("2 pounds skinless, boneless chicken thighs", "Is that skinless?"),
    ],
)
def test_how_an_ingredient_is_prepared_does_not_make_a_question_the_cooks(line: str, said: str) -> None:  # AC 17
    assert ask(Recipe("Dinner", (Ingredient(line),), ("Mix.",)), said).action == "unknown"


@pytest.mark.parametrize(
    ("line", "said"),
    [
        ("2 cups rice, cooked", "Is the rice ready?"),
        ("2 pounds skinless, boneless chicken thighs", "Should the thighs go in?"),
        ("2 large, ripe bananas", "Should the bananas go in?"),
    ],
)
def test_the_ingredient_itself_does(line: str, said: str) -> None:  # AC 17, decision 028
    assert ask(Recipe("Dinner", (Ingredient(line),), ("Mix.",)), said).action == "not_understood"


@pytest.mark.parametrize("said", ["Is the rice ready?", "Is the pepper ground?", "Should the walnuts go in?"])
def test_a_question_that_names_an_ingredient_is_the_cooks(said: str) -> None:  # AC 17, decision 028
    assert ask(LINES_ONLY, said).action == "not_understood"
