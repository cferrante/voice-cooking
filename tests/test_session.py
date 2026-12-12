"""The session's moves through the built-in recipe: AC 1-5 of step 001."""

import pytest

from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import Session

N = len(SCRAMBLED_EGGS.steps)


@pytest.fixture
def session() -> Session:
    return Session(SCRAMBLED_EGGS)


def test_start_gives_title_and_first_step(session: Session) -> None:  # AC 1
    reply = session.start()
    assert reply.action == "start"
    assert reply.text.startswith(SCRAMBLED_EGGS.title)
    assert f"Step 1 of {N}: {SCRAMBLED_EGGS.steps[0]}" in reply.text
    assert session.step == 1


@pytest.mark.parametrize("k", range(1, N))
def test_next_moves_exactly_one_step(session: Session, k: int) -> None:  # AC 2
    session.step = k
    reply = session.next()
    assert session.step == k + 1
    assert reply.text == f"Step {k + 1} of {N}: {SCRAMBLED_EGGS.steps[k]}"


def test_next_on_the_last_step_stays(session: Session) -> None:  # AC 3
    session.step = N
    reply = session.next()
    assert session.step == N
    assert "last step" in reply.text
    assert f"Step {N} of {N}" in reply.text


@pytest.mark.parametrize("k", range(2, N + 1))
def test_back_moves_exactly_one_step(session: Session, k: int) -> None:  # AC 4
    session.step = k
    reply = session.back()
    assert session.step == k - 1
    assert reply.text == f"Step {k - 1} of {N}: {SCRAMBLED_EGGS.steps[k - 2]}"


def test_back_on_the_first_step_stays(session: Session) -> None:  # AC 4
    reply = session.back()
    assert session.step == 1
    assert "first step" in reply.text


@pytest.mark.parametrize("k", range(1, N + 1))
def test_repeat_says_the_step_again_and_stays(session: Session, k: int) -> None:  # AC 5
    session.step = k
    reply = session.repeat()
    assert session.step == k
    assert reply.action == "repeat"
    assert reply.text == f"Step {k} of {N}: {SCRAMBLED_EGGS.steps[k - 1]}"


def test_recipe_is_short_and_simple() -> None:  # Scope: six ingredients and six steps
    assert len(SCRAMBLED_EGGS.ingredients) == 6
    assert N == 6
