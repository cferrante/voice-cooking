"""From the cook's words to one action, by fixed rules: AC 6-9 of step 001 (decision 005)."""

import re

import pytest

from cooking.commands import UNKNOWN_REPLY, is_command, respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import NOT_IN_RECIPE_REPLY, Session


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


@pytest.mark.parametrize("said", ["how much do I need?", "How much do i need"])
def test_how_much_with_no_ingredient_is_unknown(session: Session, said: str) -> None:  # AC 8
    assert respond(session, said, now_ns=0).action == "unknown"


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
    assert reply.text == f"The recipe says: {line}."
    assert reply.source == line
    assert session.step == 3


@pytest.mark.parametrize("said", ["how much egg", "how much eggs", "how much chive", "how much chives"])
def test_singular_or_plural_names_match(session: Session, said: str) -> None:  # AC 9
    assert respond(session, said, now_ns=0).action == "how_much"


@pytest.mark.parametrize(
    "name", ["cumin", "flour", "egg whites", "butt", "milks and honey", "2 cups of flour", "a pinch of saffron"]
)
def test_an_unknown_name_gives_no_quantity(session: Session, name: str) -> None:  # AC 7
    # The reply doesn't echo the cook's words, so a number or unit they said never comes back.
    reply = respond(session, f"how much {name}?", now_ns=0)
    assert reply.action == "not_in_recipe"
    assert reply.text == NOT_IN_RECIPE_REPLY == "The recipe doesn't say how much of that."
    assert reply.source is None
    assert not re.search(r"\d|pinch|tablespoon|teaspoon", reply.text)
    assert session.step == 3


@pytest.mark.parametrize(
    "said",
    [
        *("next", "next step", "back", "go back", "previous", "repeat", "repeat that", "again"),
        *("NEXT", "Go back.", "how much butter?", "How much flour?", "how much milk do I need"),
        *("", "   ", "skip ahead", "next next", "sing a song", "how much", "how much do I need?"),
        *("Good night.", "Good night. Next."),
    ],
)
def test_is_command_agrees_with_respond(said: str) -> None:  # AC 14, decision 019
    # is_command asks the same rules without changing a session, so voice can pick out the
    # command in what it heard; anything it accepts, respond answers, and nothing else.
    answered = respond(Session(SCRAMBLED_EGGS), said, now_ns=0).action != "unknown"
    assert is_command(said) == answered
