"""The session's timers, one for each step, with the time passed in: AC 2-5 and 11 of step 003, and
AC 1-3 of step 009 (decisions 025 and 042)."""

import ast
from pathlib import Path

import pytest

from cooking.recipe import SCRAMBLED_EGGS, Recipe
from cooking.session import Session
from cooking.timer import Timer, spoken

S = 1_000_000_000  # nanoseconds in a second
T0 = 5 * S  # any start time: a monotonic clock starts at no particular value
CORE = Path(__file__).resolve().parent.parent / "cooking"


@pytest.fixture
def session() -> Session:
    return Session(SCRAMBLED_EGGS)


def on_step(session: Session, step: int) -> Session:
    session.step = step
    return session


def test_start_on_a_step_with_a_length(session: Session) -> None:  # AC 2
    reply = on_step(session, 3).start_timer(T0)
    assert reply.action == "timer_start"
    assert reply.text == "Timer started for step 3: 20 seconds."
    assert session.timers == [Timer("step 3 timer", 3, 20, "20 seconds", T0 + 20 * S, sentence=SCRAMBLED_EGGS.steps[2])]


def test_start_on_a_range_times_its_shorter_end_and_says_the_range(session: Session) -> None:  # AC 1, 2
    reply = on_step(session, 5).start_timer(T0)
    assert reply.text == "Timer started for step 5: 2 minutes. The recipe says 2 to 3 minutes."
    assert [timer.ends_ns for timer in session.timers] == [T0 + 120 * S]


ONLY_THE_FIRST = " This step gives more than one time, and I can only time the first."


@pytest.mark.parametrize(
    ("step", "told"),
    [
        (
            "Sauté 2 to 3 minutes. Simmer until reduced by half, 1 to 1 ½ hours.",
            f"2 minutes. The recipe says 2 to 3 minutes.{ONLY_THE_FIRST}",
        ),
        ("Fry for 5 minutes, then bake for 1 hour 20 minutes.", f"5 minutes.{ONLY_THE_FIRST}"),
        ("Fry for 5 minutes, then rest for 1-1/2 hours.", f"5 minutes.{ONLY_THE_FIRST}"),
        ("Fry for 2 to 3 minutes.", "2 minutes. The recipe says 2 to 3 minutes."),  # a range is one time
        ("Fry for 5 minutes, then add the second onion.", "5 minutes."),
    ],
)
def test_a_step_with_several_times_says_only_the_first_is_timed(step: str, told: str) -> None:  # Step 009, AC 25
    session = Session(Recipe("Dinner", (), (step,)))
    assert session.start_timer(T0).text == f"Timer started for step 1: {told}"


@pytest.mark.parametrize("step", [1, 2, 4, 6])
def test_start_on_a_step_with_no_length(session: Session, step: int) -> None:  # AC 3
    reply = on_step(session, step).start_timer(T0)
    assert reply.action == "timer_none"
    assert reply.text == "The recipe gives no time for this step."
    assert session.timers == []


@pytest.mark.parametrize(
    ("elapsed_ns", "left"),
    [
        (0, "about 2 minutes"),
        (30 * S, "about 2 minutes"),  # half a minute rounds up
        (31 * S, "about 1 minute"),
        (60 * S, "about 1 minute"),
        (61 * S, "59 seconds"),
        (119 * S, "1 second"),
        (120 * S - 1, "1 second"),  # under a minute, it never says less than there is
    ],
)
def test_starting_a_steps_timer_again_says_time_left(session: Session, elapsed_ns: int, left: str) -> None:
    # AC 4, and step 009, AC 2
    on_step(session, 3).start_timer(T0)
    on_step(session, 5).start_timer(T0)
    running = list(session.timers)
    reply = session.start_timer(T0 + elapsed_ns)
    assert reply.action == "timer_running"
    assert reply.text == f"The step 5 timer is already running: {left} left."
    assert session.timers == running


def test_the_timer_keeps_running_as_the_cook_moves(session: Session) -> None:  # AC 5
    on_step(session, 3).start_timer(T0)
    running = list(session.timers)
    session.next()
    session.back()
    session.back()
    session.repeat()
    assert session.timers == running
    assert session.timer_done(T0 + 20 * S - 1) is None


def test_the_end_is_reported_once_naming_its_step(session: Session) -> None:  # AC 2, 6
    on_step(session, 3).start_timer(T0)
    session.next()
    assert session.timer_done(T0 + 20 * S - 1) is None
    done = session.timer_done(T0 + 20 * S)
    assert done is not None
    assert done.timer.step == 3
    assert done.text == "The step 3 timer is done."
    assert session.timers == []
    assert session.timer_done(T0 + 21 * S) is None  # reported once, not on every check


def test_the_end_of_a_range_says_the_range(session: Session) -> None:  # AC 1, 6
    on_step(session, 5).start_timer(T0)
    done = session.timer_done(T0 + 120 * S)
    assert done is not None and done.text == "The step 5 timer is done. The recipe says 2 to 3 minutes."


def test_a_new_timer_can_start_once_one_has_ended(session: Session) -> None:  # AC 4
    on_step(session, 3).start_timer(T0)
    session.timer_done(T0 + 20 * S)
    assert session.start_timer(T0 + 30 * S).action == "timer_start"  # step 009, AC 3: on the same step
    assert [timer.ends_ns for timer in session.timers] == [T0 + 50 * S]


def test_two_steps_timers_run_at_once_as_the_cook_moves(session: Session) -> None:  # Step 009, AC 1
    on_step(session, 3).start_timer(T0)
    first = session.timers[0]
    session.next()
    session.next()
    assert session.start_timer(T0 + S).text == "Timer started for step 5: 2 minutes. The recipe says 2 to 3 minutes."
    session.back()
    assert [(t.name, t.ends_ns) for t in session.timers] == [
        ("step 3 timer", T0 + 20 * S),
        ("step 5 timer", T0 + 121 * S),
    ]
    assert session.timers[0] is first


def test_ends_are_told_one_by_one_in_the_order_they_ended(session: Session) -> None:  # Step 009, AC 4, AC 18
    on_step(session, 5).start_timer(T0)  # ends second, though it started first
    on_step(session, 3).start_timer(T0 + S)
    assert session.next_end_ns() == T0 + 21 * S
    late = T0 + 200 * S
    told = [session.timer_done(late), session.timer_done(late), session.timer_done(late)]
    assert [done and done.text for done in told] == [
        "The step 3 timer is done.",
        "The step 5 timer is done. The recipe says 2 to 3 minutes.",
        None,
    ]
    assert session.next_end_ns() is None


def test_ends_at_the_same_moment_are_told_lower_step_first(session: Session) -> None:  # Step 009, AC 5
    on_step(session, 5).start_timer(T0)
    on_step(session, 3).start_timer(T0 + 100 * S)
    told = [session.timer_done(T0 + 120 * S), session.timer_done(T0 + 120 * S)]
    assert [done and done.timer.step for done in told] == [3, 5]


@pytest.mark.parametrize("late_ns", [0, 2 * S, 3 * 3600 * S])
def test_a_timer_past_its_end_is_not_running(session: Session, late_ns: int) -> None:  # AC 4
    # Its end not yet told: a new one starts, never "already running" with no time left, and the
    # end that waits isn't lost.
    now = T0 + 20 * S + late_ns
    on_step(session, 3).start_timer(T0)
    assert session.start_timer(now).action == "timer_start"
    assert [timer.ends_ns for timer in session.timers] == [T0 + 20 * S, now + 20 * S]
    assert session.timer_done(now) is not None and session.timer_done(now) is None


@pytest.mark.parametrize("seconds", [-1, -2, -3600])
def test_a_negative_time_is_never_spoken(seconds: int) -> None:  # AC 4
    with pytest.raises(ValueError, match="negative"):
        spoken(seconds)


def test_no_timer_reports_no_end(session: Session) -> None:  # AC 2
    assert session.timer_done(T0) is None


def test_the_core_reads_no_clock() -> None:  # AC 11, decision 025
    clocks = {"time", "datetime"}
    readers = {
        f"{path.name} imports {name}"
        for path in sorted(CORE.glob("*.py"))
        if path.name != "__main__.py"  # text mode is an edge: it owns the clock
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, ast.Import | ast.ImportFrom)
        for name in (
            [a.name.split(".")[0] for a in node.names]
            if isinstance(node, ast.Import)
            else [str(node.module).split(".")[0]]
        )
        if name in clocks
    }
    assert not readers, f"the session core reads a clock: {sorted(readers)}"
