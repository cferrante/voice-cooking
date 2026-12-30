"""From the cook's words to one action, by fixed rules: AC 6-9 of step 001 (decision 005)."""

import re

import pytest

from cooking.commands import UNKNOWN_REPLY, is_command, is_question, respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import NOT_FOUND_REPLY, NOT_UNDERSTOOD_REPLY, Reply, Session


@pytest.fixture
def session() -> Session:
    s = Session(SCRAMBLED_EGGS)
    s.step = 3
    return s


@pytest.mark.parametrize(
    ("said", "action"),
    [
        ("next", "next"),
        ("next step", "next"),
        ("back", "back"),
        ("go back", "back"),
        ("previous", "back"),
        ("repeat", "repeat"),
        ("repeat that", "repeat"),
        ("again", "repeat"),
    ],
)
def test_accepted_forms(session: Session, said: str, action: str) -> None:  # AC 9
    assert respond(session, said, now_ns=0).action == action


@pytest.mark.parametrize(
    "said", ["NEXT", "  Next step  ", "next!", "Go back.", "Repeat that?", "again...", "go   back"]
)
def test_case_spaces_and_punctuation_are_ignored(session: Session, said: str) -> None:  # AC 9
    assert respond(session, said, now_ns=0).action != "unknown"


def test_a_matched_command_moves_the_session(session: Session) -> None:  # AC 2, through respond
    respond(session, "next", now_ns=0)
    assert session.step == 4


@pytest.mark.parametrize("said", ["", "   ", "skip ahead", "next next", "nextstep", "sing a song", "how much"])
def test_anything_else_is_unknown_and_stays(session: Session, said: str) -> None:  # AC 8
    reply = respond(session, said, now_ns=0)
    assert reply.action == "unknown"
    assert reply.text == UNKNOWN_REPLY == "I can't do that yet."
    assert session.step == 3


@pytest.mark.parametrize(
    ("said", "line"),
    [
        ("how much butter?", "2 tablespoons butter"),
        ("How much milk do I need", "3 tablespoons whole milk"),
        ("how much salt", "1/4 teaspoon salt"),
        ("how much black pepper?", "a pinch of black pepper"),
        ("how much pepper", "a pinch of black pepper"),
    ],
)
def test_a_known_ingredient_quotes_its_line(session: Session, said: str, line: str) -> None:  # AC 6
    reply = respond(session, said, now_ns=0)
    assert reply.action == "how_much"
    assert reply.text == f"The ingredient list says: {line}."
    assert reply.source == line
    assert session.step == 3


@pytest.mark.parametrize("said", ["how much egg", "how much eggs", "how much chive", "how much chives"])
def test_singular_or_plural_names_match(session: Session, said: str) -> None:  # AC 9
    assert respond(session, said, now_ns=0).action == "how_much"


def gives_no_quantity(reply: Reply) -> bool:
    # A reply never echoes the cook's words, so a number or unit they said never comes back.
    return reply.source is None and not re.search(r"\d|pinch|tablespoon|teaspoon|cup", reply.text)


@pytest.mark.parametrize(
    "asked", ["flour", "cumin", "olive oil", "better", "butt", "flour do I put in", "2 cups of flour do I need"]
)
def test_a_name_that_is_not_listed_is_not_found(session: Session, asked: str) -> None:  # AC 1
    reply = respond(session, f"How much {asked}?", now_ns=0)
    assert reply.action == "not_found"
    assert reply.text == NOT_FOUND_REPLY == "I didn't find that ingredient."
    assert gives_no_quantity(reply)
    assert session.step == 3


@pytest.mark.parametrize(
    "asked",
    ["butter can I put in", "eggs are left", "egg whites", "black pepper goes in", "milks and honey", "peanut butter"],
)
def test_a_listed_name_in_another_form_is_not_understood(session: Session, asked: str) -> None:  # AC 3
    # The recipe does hold the ingredient, so the cook is never told that it wasn't found.
    reply = respond(session, f"How much {asked}?", now_ns=0)
    assert reply.action == "not_understood"
    assert reply.text == NOT_UNDERSTOOD_REPLY == "I didn't understand that question."
    assert gives_no_quantity(reply)
    assert session.step == 3


@pytest.mark.parametrize(
    "asked", ["does it cost", "longer is this going to take", "do you love me", "all purpose flour", "2 cups of flour"]
)
def test_a_longer_how_much_that_names_nothing_listed_is_unknown(session: Session, asked: str) -> None:  # AC 5
    reply = respond(session, f"How much {asked}?", now_ns=0)
    assert reply.action == "unknown"
    assert gives_no_quantity(reply)
    assert session.step == 3


@pytest.mark.parametrize(
    "said",
    [
        *("How much do I need?", "How much do I put in?", "How much should I use?", "How much do I add?"),
        *("How much do I need to add?", "How much can I use?"),
        *("How much longer do I cook it?", "How much time do I have left?"),
    ],
)
def test_a_how_much_that_names_nothing_is_not_told_not_found(session: Session, said: str) -> None:  # AC 3
    # No ingredient was named, so none was looked for.
    assert respond(session, said, now_ns=0).action == "not_understood"


@pytest.mark.parametrize("said", ["How much is that?", "How much longer?", "How much time?"])
def test_a_short_how_much_that_names_nothing_is_unknown(session: Session, said: str) -> None:  # AC 5
    assert respond(session, said, now_ns=0).action == "unknown"


@pytest.mark.parametrize("asked", ["buttercup", "eggplant", "milkshake"])
def test_an_ingredient_inside_a_longer_word_is_not_named(session: Session, asked: str) -> None:  # AC 1
    assert respond(session, f"how much {asked}?", now_ns=0).action == "not_found"


@pytest.mark.parametrize(
    "said",
    [
        *("next", "next step", "back", "go back", "previous", "repeat", "repeat that", "again"),
        *("NEXT", "Go back.", "how much butter?", "How much flour?", "how much milk do I need"),
        *("", "   ", "skip ahead", "next next", "sing a song", "how much"),
        *("Good night.", "Good night. Next."),
        *("How much butter do I put in?", "How much flour do I put in?", "How much does it cost?"),
        *("How many eggs do I use?", "how much do I need?", "How hot should the pan be?"),
    ],
)
def test_what_is_said_is_a_command_a_question_or_neither(said: str) -> None:  # AC 4, decision 028
    # Voice asks these two of each clause it heard, without changing a session, to choose the one to
    # answer: they must agree with what `respond` then does.
    action = respond(Session(SCRAMBLED_EGGS), said, now_ns=0).action
    unanswered = ("not_understood", "not_found")
    assert is_command(said, SCRAMBLED_EGGS) == (action not in ("unknown", *unanswered))
    assert is_question(said, SCRAMBLED_EGGS) == (action in unanswered)


WHICH_STEP = ["what step am i on", "which step am i on", "what step is this"]


@pytest.mark.parametrize("said", [*WHICH_STEP, "What step am I on?", "Which step am I on?"])
@pytest.mark.parametrize("step", [1, 3, 6])
def test_which_step_gives_its_number_alone(session: Session, said: str, step: int) -> None:  # Step 009, AC 12
    session.step = step
    reply = respond(session, said, now_ns=0)
    assert (reply.action, reply.text) == ("which_step", f"Step {step} of 6.")
    assert session.step == step
    assert is_command(said, session.recipe)
