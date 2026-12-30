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
        "stop all timers",  # heard 17 times in 20 (decision 044)
        "stop the step timer",
        "stop the timer for step",
        "stop the step 3 timer for step 5",
        "stop the step 3 and 5 timer",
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


CHECK = [
    "how long is left",
    "how much time is left",
    "check the timer",
    "check the timers",
    "how long is left on the timer",
]
SOUP = Recipe(
    "Soup", (Ingredient("1 onion"),), ("Boil for 12 minutes.", "Fry for 50 seconds.", "Stir.", "Rest for 5 minutes.")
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
    assert reply.text == "The step 2 timer has 50 seconds left. The step 1 timer has about 12 minutes left."
    assert session.timers == running and session.step == 3


def test_time_left_is_never_less_than_there_is() -> None:  # Step 009, AC 7
    assert respond(soup(2), CHECK[0], now_ns=50 * S - 1).text == "The step 2 timer has 1 second left."


@pytest.mark.parametrize("said", CHECK)
def test_with_no_timer_the_reply_says_so(said: str) -> None:  # Step 009, AC 11
    assert respond(soup(), said, now_ns=0).text == "No timer is running."
    assert respond(soup(2), said, now_ns=50 * S).text == "No timer is running."  # ended, and about to be told


@pytest.mark.parametrize("said", CHECK)
def test_a_check_is_a_command(said: str) -> None:  # Step 009, AC 7: it is answered at once, over a reply
    assert is_command(said, SOUP)


@pytest.mark.parametrize("said", ["stop the timer", "Cancel the timer."])
def test_the_only_timer_is_stopped(said: str) -> None:  # Step 009, AC 8
    session = soup(2)
    reply = respond(session, said, now_ns=S)
    assert (reply.action, reply.text) == ("timer_stop", "The step 2 timer is stopped.")
    assert session.timers == []
    assert session.timer_done(3600 * S) is None  # AC 9: never announced


@pytest.mark.parametrize("said", ["stop the timer", "cancel the timer"])
def test_with_several_none_is_stopped_and_each_is_named(said: str) -> None:  # Step 009, AC 8
    session = soup(1, 2, 4)
    running = list(session.timers)
    reply = respond(session, said, now_ns=S)
    assert reply.action == "timer_not_stopped"
    assert reply.text == (
        "The step 2 timer, the step 4 timer and the step 1 timer are running. "
        'Say which one, such as "stop the step 2 timer".'
    )
    assert session.timers == running


@pytest.mark.parametrize(
    "said",
    [
        "stop the step 2 timer",
        "cancel the step two timer",
        "Stop the step 2 timer.",
        "Cancel the Step Two timer!",
        "Stop step 2 timer.",
        "cancel step two timer",
        "Stop the timer for step 2.",
        "cancel the timer for step two",
    ],
)
def test_a_named_timer_is_the_only_one_stopped(said: str) -> None:  # Step 009, AC 9
    session = soup(1, 2)
    kept = session.timers[0]
    reply = respond(session, said, now_ns=S)
    assert (reply.action, reply.text) == ("timer_stop", "The step 2 timer is stopped.")
    assert session.timers == [kept]


def test_a_step_number_is_read_as_a_word_or_a_digit() -> None:  # Step 009, AC 9
    steps = Recipe("Long", (), ("Boil for 1 minute.",) * 21)
    words = (
        "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen twenty"
    ).split()
    for number, word in [*enumerate(words, 1), (21, "21")]:
        session = Session(steps)
        session.step = number
        session.start_timer(0)
        assert respond(session, f"stop the step {word} timer", now_ns=S).text == f"The step {number} timer is stopped."


@pytest.mark.parametrize(
    ("running", "said", "told"),
    [
        ((), "stop the timer", "No timer is running."),
        ((), "stop the step 2 timer", "The step 2 timer isn't running."),
        ((1,), "stop the step 2 timer", "The step 2 timer isn't running."),
        ((1,), "stop the step 9 timer", "The step 9 timer isn't running."),
    ],
)
def test_with_no_such_timer_nothing_changes(running: tuple[int, ...], said: str, told: str) -> None:  # Step 009, AC 11
    session = soup(*running)
    before = list(session.timers)
    reply = respond(session, said, now_ns=S)
    assert (reply.action, reply.text) == ("timer_not_stopped", told)
    assert session.timers == before


def just_ended(*others: int) -> Session:
    """The step 2 timer was told as done at 50 s, with the timers of `others` running."""
    session = soup(2, *others)
    assert session.timer_done(50 * S) is not None
    return session


def test_stop_just_after_an_end_stops_no_other_timer() -> None:  # Step 009, AC 10
    session = just_ended(1)
    reply = respond(session, "stop the timer", now_ns=79 * S)
    assert reply.action == "timer_not_stopped"
    assert reply.text == "The step 2 timer is already done. The step 1 timer is still running."
    assert len(session.timers) == 1
    # From 30 seconds on, it means the one that runs.
    assert respond(session, "stop the timer", now_ns=81 * S).text == "The step 1 timer is stopped."


def test_stop_just_after_an_end_with_none_or_several_running() -> None:  # Step 009, AC 10
    done = "The step 2 timer is already done."
    assert respond(just_ended(), "stop the timer", now_ns=51 * S).text == done
    assert respond(just_ended(), "stop the step 2 timer", now_ns=51 * S).text == done
    told = respond(just_ended(1, 4), "stop the timer", now_ns=51 * S).text
    assert told == f"{done} The step 4 timer and the step 1 timer are still running."


def test_an_end_not_told_yet_counts_as_just_ended() -> None:  # Step 009, AC 10
    session = soup(1, 2)
    reply = respond(session, "stop the timer", now_ns=50 * S)  # its end is told right before this reply
    assert reply.text == "The step 2 timer is already done. The step 1 timer is still running."
    assert session.timer_done(50 * S) is not None


def test_a_named_timer_is_stopped_even_just_after_an_end() -> None:  # Step 009, AC 9
    assert respond(just_ended(1), "stop the step 1 timer", now_ns=51 * S).text == "The step 1 timer is stopped."


@pytest.mark.parametrize("step", [1, 2])  # another step's timer, and the same step's again
def test_a_timer_started_before_the_end_was_told_is_the_one_meant(step: int) -> None:  # Step 009, AC 8
    session = soup(2)  # it ends at 50 s, while the cook is saying "start the timer"
    session.step = step
    session.start_timer(51 * S)
    assert session.timer_done(51 * S) is not None  # told right before the start
    assert respond(session, "stop the timer", now_ns=60 * S).text == f"The step {step} timer is stopped."


def test_a_timer_started_after_an_end_not_told_yet_is_the_one_meant() -> None:  # Step 009, AC 8
    session = soup(2)
    session.step = 1
    session.start_timer(51 * S)
    assert respond(session, "stop the timer", now_ns=52 * S).text == "The step 1 timer is stopped."


def test_a_timer_started_after_the_end_is_the_one_meant() -> None:  # Step 009, AC 8
    session = just_ended()
    session.step = 2
    session.start_timer(51 * S)
    assert respond(session, "stop the timer", now_ns=52 * S).text == "The step 2 timer is stopped."


@pytest.mark.parametrize(
    "said", ["stop the timer", "cancel the timer", "stop the step 2 timer", "cancel the step two timer"]
)
def test_a_stop_is_a_command(said: str) -> None:  # Step 009, AC 8, AC 9
    assert is_command(said, SOUP)


def test_a_long_time_left_is_told_in_hours_and_minutes() -> None:  # Step 009, AC 7
    session = Session(Recipe("Broth", (), ("Simmer for 2 hours.",)))
    session.start_timer(0)
    assert (
        respond(session, CHECK[0], now_ns=55 * 60 * S - 20 * S).text
        == "The step 1 timer has about 1 hour 5 minutes left."
    )
