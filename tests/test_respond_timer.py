"""The timer command, beside the four: AC 2 of step 003 (decision 024)."""

import pytest

from cooking.commands import is_command, respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import Session
from voice.handler import handle

S = 1_000_000_000
FORMS = ["start timer", "start the timer", "set a timer", "set the timer"]


@pytest.fixture
def session() -> Session:
    s = Session(SCRAMBLED_EGGS)
    s.step = 3
    return s


@pytest.mark.parametrize("said", FORMS)
def test_each_form_starts_the_timer(session: Session, said: str) -> None:  # AC 2
    reply = respond(session, said, now_ns=7 * S)
    assert reply.action == "timer_start"
    assert session.timer is not None and session.timer.ends_ns == 27 * S


@pytest.mark.parametrize("said", ["Start timer.", "  SET THE TIMER ", "start   the timer!"])
def test_case_spaces_and_punctuation_are_ignored(session: Session, said: str) -> None:  # AC 2
    assert respond(session, said, now_ns=0).action == "timer_start"


@pytest.mark.parametrize("said", FORMS)
def test_each_form_is_a_command(said: str) -> None:  # AC 2, decision 019: it interrupts a reply
    assert is_command(said)


@pytest.mark.parametrize("said", ["timer", "start", "set a timer for 10 minutes", "stop timer", "cancel the timer"])
def test_other_timer_words_are_not_commands(session: Session, said: str) -> None:  # AC 2
    assert not is_command(said)
    assert respond(session, said, now_ns=0).action == "unknown"
    assert session.timer is None


def test_the_command_on_a_step_with_no_length(session: Session) -> None:  # AC 3
    session.step = 1
    assert respond(session, "start timer", now_ns=0).action == "timer_none"


def test_the_other_commands_leave_the_timer_alone(session: Session) -> None:  # AC 5
    respond(session, "start timer", now_ns=0)
    running = session.timer
    for said in ["next", "back", "repeat", "how much butter"]:
        respond(session, said, now_ns=S)
    assert session.timer == running


def test_the_voice_handler_passes_its_time_through(session: Session) -> None:  # AC 2, by voice
    reply = handle(session, "Okay. Start the timer.", now_ns=7 * S)
    assert reply is not None and reply.action == "timer_start"
    assert session.timer is not None and session.timer.ends_ns == 27 * S
