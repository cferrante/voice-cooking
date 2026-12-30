"""The timer commands: AC 2 of step 003, and AC 7 to 11 of step 009 (decisions 024 and 044)."""

import pytest

from cooking.commands import is_command, respond
from cooking.recipe import SCRAMBLED_EGGS, Ingredient, Recipe
from cooking.session import Session
from voice.handler import handle

S = 1_000_000_000
# The forms speech-to-text heard 20 times in 20 (decision 024's update of 2026-12-14).
FORMS = ["start the timer", "set a timer"]


@pytest.fixture
def session() -> Session:
    s = Session(SCRAMBLED_EGGS)
    s.step = 3
    return s


@pytest.mark.parametrize("said", FORMS)
def test_each_form_starts_the_timer(session: Session, said: str) -> None:  # AC 2
    reply = respond(session, said, now_ns=7 * S)
    assert reply.action == "timer_start"
    assert [timer.ends_ns for timer in session.timers] == [27 * S]


@pytest.mark.parametrize("said", ["Start the timer.", "  SET A TIMER ", "start   the timer!"])
def test_case_spaces_and_punctuation_are_ignored(session: Session, said: str) -> None:  # AC 2
    assert respond(session, said, now_ns=0).action == "timer_start"


@pytest.mark.parametrize("said", FORMS)
def test_each_form_is_a_command(said: str) -> None:  # AC 2, decision 019: it interrupts a reply
    assert is_command(said, SCRAMBLED_EGGS)


@pytest.mark.parametrize(
    "said",
    [
        "timer",
        "start",
        "start timer",  # heard as "Star Timer" 18 times in 20: not accepted, so not taught
        "set the timer",
        "set a timer for 10 minutes",
        "stop timer",
        "cancel the timer",
    ],
)
def test_other_timer_words_are_not_commands(session: Session, said: str) -> None:  # AC 2
    assert not is_command(said, SCRAMBLED_EGGS)
    assert respond(session, said, now_ns=0).action == "unknown"
    assert session.timers == []


def test_the_command_on_a_step_with_no_length(session: Session) -> None:  # AC 3
    session.step = 1
    assert respond(session, "start the timer", now_ns=0).action == "timer_none"


def test_the_other_commands_leave_the_timer_alone(session: Session) -> None:  # AC 5
    respond(session, "start the timer", now_ns=0)
    running = list(session.timers)
    for said in ["next", "back", "repeat", "how much butter"]:
        respond(session, said, now_ns=S)
    assert session.timers == running


def test_the_voice_handler_passes_its_time_through(session: Session) -> None:  # AC 2, by voice
    reply = handle(session, "Okay. Start the timer.", now_ns=7 * S)
    assert reply is not None and reply.action == "timer_start"
    assert [timer.ends_ns for timer in session.timers] == [27 * S]


CHECK = ["how long is left", "how much time is left", "check the timer", "check the timers"]
SOUP = Recipe(
    "Soup", (Ingredient("1 onion"),), ("Boil for 12 minutes.", "Fry for 90 seconds.", "Stir.", "Rest for 5 minutes.")
)


def soup(*steps: int) -> Session:
    """The soup, with these steps' timers started at 0 s, in this order. The cook is on step 3."""
    session = Session(SOUP)
    for session.step in steps:
        session.start_timer(0)
    session.step = 3
    return session


@pytest.mark.parametrize("said", [*CHECK, "How long is left?", "Check the timers."])
def test_every_timer_is_told_the_next_to_end_first(said: str) -> None:  # Step 009, AC 7
    session = soup(1, 2)
    running = list(session.timers)
    reply = respond(session, said, now_ns=0)
    assert reply.action == "timer_left"
    assert reply.text == "The step 2 timer has 1 minute 30 seconds left. The step 1 timer has 12 minutes left."
    assert session.timers == running and session.step == 3


def test_time_left_is_never_less_than_there_is() -> None:  # Step 009, AC 7
    assert respond(soup(2), CHECK[0], now_ns=90 * S - 1).text == "The step 2 timer has 1 second left."


@pytest.mark.parametrize("said", CHECK)
def test_with_no_timer_the_reply_says_so(said: str) -> None:  # Step 009, AC 11
    assert respond(soup(), said, now_ns=0).text == "No timer is running."
    assert respond(soup(2), said, now_ns=90 * S).text == "No timer is running."  # ended, and about to be told


@pytest.mark.parametrize("said", CHECK)
def test_a_check_is_a_command(said: str) -> None:  # Step 009, AC 7: it is answered at once, over a reply
    assert is_command(said, SOUP)
