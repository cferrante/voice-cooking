"""The scripted run: AC 19 of step 008. It gives the same counts every time, and lower ones when the
session is broken on purpose."""

import io
import re
from array import array
from collections.abc import Callable, Iterator, Sequence
from dataclasses import replace
from typing import Any

import pytest

from cooking.recipe import SCRAMBLED_EGGS, Ingredient, Recipe
from cooking.session import End, Reply, Session
from measure.__main__ import main
from measure.from_recipe import from_recipe
from measure.scripted import SCRIPT, Ask, Counts, Result, Wait, spoken_run, typed_run
from voice.utterance import SILENCE_S

STEPS = sum(isinstance(e, Ask) and e.about == "step" for e in SCRIPT)
QUANTITIES = sum(isinstance(e, Ask) and e.about == "quantity" for e in SCRIPT)
TIMERS = sum(isinstance(e, Wait) and e.rings is not None for e in SCRIPT)
ALL_RIGHT = Counts(step=STEPS, steps=STEPS, quantity=QUANTITIES, quantities=QUANTITIES, timer=TIMERS, timers=TIMERS)


class Letters:
    """Speech that can't be misheard: a voice that says each letter as one sample, and an ear that
    reads them back."""

    sample_rate = 16_000

    def synthesize(self, text: str) -> Iterator[bytes]:
        yield array("h", map(ord, text)).tobytes()

    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        return "".join(map(chr, filter(None, array("h", pcm))))


def typed() -> Counts:
    return typed_run().counts


def spoken() -> Counts:
    return spoken_run(Letters(), Letters(), Letters()).counts


RUNS = pytest.mark.parametrize("run", [typed, spoken])


@RUNS
def test_every_answer_is_right_and_two_runs_agree(run: Callable[[], Counts]) -> None:  # AC 19
    first = run()
    assert replace(first, longest_wait_us=None) == ALL_RIGHT
    assert replace(run(), longest_wait_us=None) == ALL_RIGHT
    assert (first.longest_wait_us is None) == (run is typed)


@pytest.mark.parametrize("run", [typed_run, lambda: spoken_run(Letters(), Letters(), Letters())])
def test_nothing_is_missed(run: Callable[[], Result]) -> None:  # AC 19; step 009, AC 21
    assert run().misses == []


def test_a_slow_computer_loses_no_timer_and_its_wait_shows(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 19
    now = 0

    class Slow(Letters):
        def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
            nonlocal now
            now += 6_000_000_000  # longer than some timers have left
            return super().transcribe(pcm, names)

    monkeypatch.setattr("measure.scripted.time.perf_counter_ns", lambda: now)
    result = spoken_run(Letters(), Letters(), Slow())
    assert result.misses == []
    assert result.counts.longest_wait_us == round((SILENCE_S + 6) * 1_000_000)


def test_the_script_asks_enough() -> None:  # AC 19; step 009, AC 21
    assert STEPS >= 8 and QUANTITIES >= 6 and TIMERS >= 4
    checked = {e.said for e in SCRIPT if isinstance(e, Ask) and e.about == "other" and e.right}
    assert checked >= {"What step am I on?", "How long is left?", "Stop the timer.", "Stop the step three timer."}


START_TIMER = Session.start_timer


def _keeps_one_timer(session: Session, now_ns: int) -> Reply:
    reply = START_TIMER(session, now_ns)
    session.timers = session.timers[-1:]
    return reply


@RUNS
def test_a_session_that_loses_a_second_timer_counts_lower(
    run: Callable[[], Counts], monkeypatch: pytest.MonkeyPatch
) -> None:  # Step 009, AC 21
    monkeypatch.setattr(Session, "start_timer", _keeps_one_timer)
    assert run().timer < TIMERS


def _stops_nothing(_session: Session, _step: int | None, _now_ns: int) -> Reply:
    return Reply("timer_stop", "The step 3 timer is stopped.")


def test_a_wrong_answer_and_a_stopped_timer_that_ends_are_shown(
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # Step 009, AC 21
    monkeypatch.setattr(Session, "stop_timer", _stops_nothing)
    misses = typed_run().misses
    assert any(miss.startswith("timer: ") and "The step 3 timer is done." in miss for miss in misses)
    assert any(miss.startswith("other: 'Stop the timer.'") for miss in misses)


def _skips_a_step(session: Session) -> Reply:
    session.step = min(session.step + 2, session.total)
    return Reply("next", session.current())


def _another_line(session: Session, _asked: str) -> Reply:
    return Reply("how_much", f"The ingredient list says: {session.recipe.ingredients[0].line}.")


def _made_up(_session: Session, _asked: str) -> Reply:
    return Reply("how_much", "The ingredient list says: 5 cups butter.")


def _never(_session: Session, _now_ns: int) -> None:
    return None


def _early(session: Session, _now_ns: int) -> End | None:
    if not session.timers:
        return None
    ended = session.timers.pop()
    return End(ended, f"The {ended.name} is done.")


@RUNS
@pytest.mark.parametrize(
    ("method", "broken", "count"),
    [
        ("next", _skips_a_step, "step"),
        ("repeat", lambda session: Reply("repeat", "Step 9 of 9: Rest."), "step"),
        ("how_much", _another_line, "quantity"),
        ("how_much", _made_up, "quantity"),
        ("timer_done", _never, "timer"),
        ("timer_done", _early, "timer"),
    ],
)
def test_a_broken_session_counts_lower(
    run: Callable[[], Counts], method: str, broken: Any, count: str, monkeypatch: pytest.MonkeyPatch
) -> None:  # AC 19
    monkeypatch.setattr(Session, method, broken)
    assert getattr(run(), count) < getattr(ALL_RIGHT, count)


@RUNS
def test_a_made_up_amount_is_counted(run: Callable[[], Counts], monkeypatch: pytest.MonkeyPatch) -> None:  # AC 19
    monkeypatch.setattr(Session, "how_much", _made_up)
    assert run().made_up >= QUANTITIES


def test_what_isnt_heard_is_counted_and_shown() -> None:  # AC 19
    class Deaf(Letters):
        def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
            heard = super().transcribe(pcm)
            return "" if "butter" in heard else heard

    result = spoken_run(Letters(), Letters(), Deaf())
    assert 0 < result.counts.quantity < QUANTITIES and result.counts.step == STEPS
    assert any("butter" in miss for miss in result.misses)


EGGS = Session(SCRAMBLED_EGGS)
CUT = Recipe("Dip", (Ingredient("1 cup beans"), Ingredient("2 cups cream; and more")), ("Rest for 90 seconds.",))


@pytest.mark.parametrize(
    ("reply", "recipe", "expected"),
    [
        (EGGS.start().text, SCRAMBLED_EGGS, True),
        (EGGS.back().text, SCRAMBLED_EGGS, True),
        ("The ingredient list says: 2 tablespoons butter.", SCRAMBLED_EGGS, True),
        ("The ingredient list says: 1 cup beans; and 2 cups cream; and more.", CUT, True),
        ("I didn't find that ingredient.", SCRAMBLED_EGGS, True),
        ("The recipe gives no time for this step.", SCRAMBLED_EGGS, True),
        ("Timer started for step 5: 2 minutes. The recipe says 2 to 3 minutes.", SCRAMBLED_EGGS, True),
        ("Timer started for step 1: 1 minute 30 seconds. The recipe says 90 seconds.", CUT, True),
        ("The step 3 timer is already running: 7 seconds left.", SCRAMBLED_EGGS, True),
        ("The step 3 timer is done.", SCRAMBLED_EGGS, True),
        ("", SCRAMBLED_EGGS, True),
        # Made up.
        ("The ingredient list says: 3 tablespoons butter.", SCRAMBLED_EGGS, False),
        ("The ingredient list says: butter.", SCRAMBLED_EGGS, False),
        ("You need about two cups of butter.", SCRAMBLED_EGGS, False),
        ("Step 2 of 6: Melt the butter.", SCRAMBLED_EGGS, False),
        ("Step 7 of 7: Serve.", SCRAMBLED_EGGS, False),
        ("Step 3 of 6: " + SCRAMBLED_EGGS.steps[1], SCRAMBLED_EGGS, False),
        ("Timer started for step 5: 3 minutes. The recipe says 2 to 3 minutes.", SCRAMBLED_EGGS, False),
        ("Timer started for step 2: 5 minutes.", SCRAMBLED_EGGS, False),
        ("The step 3 timer is already running: 25 seconds left.", SCRAMBLED_EGGS, False),
        ("The step 2 timer is done.", SCRAMBLED_EGGS, False),
    ],
)
def test_a_reply_is_from_the_recipe_or_made_up(reply: str, recipe: Recipe, expected: bool) -> None:  # AC 19, AC 26
    assert from_recipe(reply, recipe) == expected


ONLY_THE_FIRST = " This step gives more than one time, and I can only time the first."


@pytest.mark.parametrize(
    ("step", "told", "expected"),
    [
        ("Simmer for 2 1/2 to 3 hours.", "3 hours.", False),  # what an earlier version of the timer said
        ("Simmer for 1½ to 2 hours.", "2 hours.", False),
        ("Fry 2 or 3 minutes.", "3 minutes.", False),
        ("Fry 2 or 3 minutes.", "2 minutes.", False),  # the range has to be told
        ("Fry 2 or 3 minutes.", "2 minutes. The recipe says 2 or 3 minutes.", True),
        ("Bake 1 hour 20 minutes.", "1 hour.", False),
        ("Bake 1 hour 20 minutes.", "20 minutes.", False),
        ("Bake 20 minutes.", "20 minutes.", True),
        ("Fry 5 minutes, then bake 9 minutes.", f"5 minutes.{ONLY_THE_FIRST}", True),  # step 009, AC 25
        ("Fry 5 minutes, then bake 1 hour 20 minutes.", f"5 minutes.{ONLY_THE_FIRST}", True),
        ("Bake 20 minutes.", f"20 minutes.{ONLY_THE_FIRST}", False),
        ("Bake 2 to 3 minutes.", f"2 minutes. The recipe says 2 to 3 minutes.{ONLY_THE_FIRST}", False),
    ],
)
def test_a_timer_is_checked_without_the_timers_own_rules(step: str, told: str, expected: bool) -> None:  # AC 26
    recipe = Recipe("Dinner", (Ingredient("1 egg"),), (step,))
    assert from_recipe(f"Timer started for step 1: {told}", recipe) == expected


SOUP = Recipe("Soup", (), ("Boil for 12 minutes.", "Fry for 90 seconds.", "Stir."))


@pytest.mark.parametrize(
    ("reply", "expected"),
    [
        ("No timer is running.", True),
        ("The step 2 timer has about 2 minutes left. The step 1 timer has about 12 minutes left.", True),
        ("The step 2 timer has 5 seconds left.", True),
        ("The step 2 timer has about 3 minutes left.", False),  # more than the recipe gives
        ("The step 2 timer has 2 minutes left.", False),
        ("The step 2 timer has about 5 seconds left.", False),
        ("The step 2 timer has 5 seconds left. The step 1 timer has 13 minutes left.", False),
        ("The step 3 timer has 5 seconds left.", False),  # that step gives no time
        ("The step 9 timer has 5 seconds left.", False),
        ("The step 2 timer is stopped.", True),
        ("The step 9 timer isn't running.", True),  # it claims nothing
        ("Step 3 of 3.", True),
        ("Step 4 of 3.", False),
        ("Step 1 of 4.", False),
        ("The step 2 timer is already done. The step 1 timer is still running.", True),
        ('The step 2 timer and the step 1 timer are running. Say which one, such as "stop the step 2 timer".', True),
        ("The step 3 timer is stopped.", False),
        ("The step 2 timer is already done. The step 3 timer is still running.", False),
        ('The step 2 timer and the step 1 timer are running. Say which one, such as "stop the step 3 timer".', False),
    ],
)
def test_what_is_told_of_the_timers_is_the_recipes(reply: str, expected: bool) -> None:  # Step 009, AC 21, AC 26
    assert from_recipe(reply, SOUP) == expected


def test_every_reply_the_session_gives_is_from_the_recipe() -> None:  # AC 26
    session, now = Session(SCRAMBLED_EGGS), 0
    ends: list[End] = []
    replies = [session.start(), session.back(), session.repeat(), session.how_much("eggs"), session.how_much("ham")]
    for _ in SCRAMBLED_EGGS.steps:
        replies += [session.start_timer(now), session.start_timer(now + 1)]
        for timer in list(session.timers):
            now = timer.ends_ns
            ends += [end for end in [session.timer_done(now)] if end]
        replies.append(session.next())
    assert len(ends) == 2
    told = [*(reply.text for reply in replies), *(end.text for end in ends)]
    assert [text for text in told if not from_recipe(text, SCRAMBLED_EGGS)] == []


def test_the_command_prints_a_row_for_the_results() -> None:  # AC 19
    out = io.StringIO()
    assert main(["scripted"], out) == 0
    row = next(line for line in out.getvalue().splitlines() if line.startswith("| 2"))
    right = f"{STEPS} of {STEPS} | {QUANTITIES} of {QUANTITIES} | {TIMERS} of {TIMERS} | 0 | Not measured |"
    assert re.fullmatch(r"\| \d{4}-\d\d-\d\d \| \d+\.\d+\.\d+ \| Scripted \| Built-in eggs \| Typed \| .*", row)
    assert row.endswith(right)


@pytest.mark.model
def test_in_a_synthetic_voice_two_runs_agree() -> None:  # AC 19
    from voice.stt_whisper import WhisperTranscriber
    from voice.tts_piper import PiperSynthesizer

    cook, whisper = PiperSynthesizer.installed(steady=True), WhisperTranscriber.installed()
    first, second = (spoken_run(cook, cook, whisper) for _ in range(2))
    assert replace(first.counts, longest_wait_us=None) == replace(second.counts, longest_wait_us=None)
    assert first.counts.made_up == 0 and first.counts.step == STEPS, first.misses
