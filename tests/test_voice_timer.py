"""The agent announces the timer's end: AC 6, 7 and 10 of step 003 (decision 025). Pure: stand-in
speech, a clock the test sets, a fake sleep; no Pipecat, no model. The pipeline's part runs with
the models in tests/test_voice_agent.py."""

import asyncio

import pytest

from cooking.recipe import SCRAMBLED_EGGS
from cooking.turnlog import Turn
from tests.standins import StandInSynthesizer, StandInTranscriber
from voice.conversation import Conversation, Said, Speak
from voice.timer_watch import announce_at_end

S = 1_000_000_000
DONE = "The step 3 timer is done."


class SetClock:
    """A monotonic clock that reads whatever the test last set."""

    def __init__(self, ns: int = 0) -> None:
        self.ns = ns

    def __call__(self) -> int:
        return self.ns


def started_timer(clock: SetClock) -> tuple[Conversation, list[Turn]]:
    """A conversation on step 3 whose cook said "start the timer" at 7 s: the timer ends at 27 s."""
    turns: list[Turn] = []
    talk = Conversation(
        StandInTranscriber("start the timer"), StandInSynthesizer(), turns.append, clock_ns=clock, now=lambda: "t"
    )
    talk.session.step = 3
    clock.ns = 7 * S
    talk.speech_started()
    talk.audio(b"\x01\x00" * 160)
    list(talk.speech_stopped(ended_ns=clock.ns))
    turns.clear()
    return talk, turns


def test_the_end_is_when_the_cook_started_it_plus_its_length() -> None:  # AC 6
    clock = SetClock()
    talk, _ = started_timer(clock)
    assert talk.timer_ends_ns() == 27 * S


def test_no_timer_has_no_end() -> None:  # AC 6
    talk = Conversation(StandInTranscriber(), StandInSynthesizer(), lambda _turn: None, clock_ns=SetClock())
    assert talk.timer_ends_ns() is None


def test_before_the_end_nothing_is_said_or_logged() -> None:  # AC 6
    clock = SetClock()
    talk, turns = started_timer(clock)
    clock.ns = 27 * S - 1
    assert list(talk.timer_end()) == []
    assert turns == []
    assert talk.timer_ends_ns() == 27 * S  # still running


def test_at_the_end_it_is_said_naming_its_step_and_logged_once() -> None:  # AC 6, AC 9
    clock = SetClock()
    talk, turns = started_timer(clock)
    talk.session.step = 4  # the cook has moved on
    clock.ns = 27 * S
    events = list(talk.timer_end())
    assert events[0] == Said(DONE)
    assert len(events) > 1 and all(isinstance(e, Speak) and e.pcm for e in events[1:])
    (line,) = turns
    assert line.recipe == SCRAMBLED_EGGS.title  # step 008, AC 18
    assert (line.source, line.action, line.reply, line.timer_step, line.step_before) == (
        "timer",
        "timer_done",
        DONE,
        3,
        4,
    )
    assert talk.timer_ends_ns() is None
    assert list(talk.timer_end()) == []  # once
    assert len(turns) == 1


def test_an_announcement_cut_short_is_still_logged_once() -> None:  # AC 7
    clock = SetClock()
    talk, turns = started_timer(clock)
    clock.ns = 30 * S
    events = talk.timer_end()
    assert next(events) == Said(DONE)
    events.close()  # a command said over it
    assert [t.action for t in turns] == ["timer_done"]


class FakeSleep:
    """`asyncio.sleep` on the fake clock: records each wait and moves the clock by it, less
    `early_ns` the first time, as a real sleep may wake a little early."""

    def __init__(self, clock: SetClock, early_ns: int = 0) -> None:
        self.clock, self.early_ns, self.waits = clock, early_ns, []  # type: ignore[var-annotated]

    async def __call__(self, seconds: float) -> None:
        self.waits.append(seconds)
        self.clock.ns += round(seconds * S) - self.early_ns
        self.early_ns = 0


def run_watch(clock: SetClock, sleep: FakeSleep, ends_ns: int) -> list[int]:
    announced: list[int] = []

    async def announce() -> None:
        announced.append(clock.ns)

    asyncio.run(announce_at_end(ends_ns, clock, announce, sleep=sleep))
    return announced


def test_it_waits_until_the_end_then_announces_once() -> None:  # AC 6: within 1 s, here 0 s
    clock = SetClock(7 * S)
    sleep = FakeSleep(clock)
    assert run_watch(clock, sleep, 27 * S) == [27 * S]
    assert sleep.waits == [20.0]


def test_woken_early_it_waits_again() -> None:  # AC 6
    clock = SetClock(7 * S)
    sleep = FakeSleep(clock, early_ns=1_000)
    assert run_watch(clock, sleep, 27 * S) == [27 * S]
    assert len(sleep.waits) == 2 and sleep.waits[1] == pytest.approx(1e-6)


def test_an_end_already_past_is_announced_without_waiting() -> None:  # AC 6
    clock = SetClock(30 * S)
    sleep = FakeSleep(clock)
    assert run_watch(clock, sleep, 27 * S) == [30 * S]
    assert sleep.waits == []


def test_cancelled_before_the_end_nothing_is_announced() -> None:  # AC 10: the page closed
    announced: list[str] = []

    async def announce() -> None:
        announced.append("spoken")

    async def close_the_page() -> None:
        watch = asyncio.create_task(announce_at_end(time_ns() + 60 * S, time_ns, announce))
        await asyncio.sleep(0)  # let it start waiting
        watch.cancel()
        with pytest.raises(asyncio.CancelledError):
            await watch
        assert watch.done()

    def time_ns() -> int:
        return asyncio.get_running_loop().time().__int__() * S

    asyncio.run(close_the_page())
    assert announced == []


def test_a_closed_page_cancels_its_timer_task() -> None:  # AC 10: no task left running
    from voice.pipeline import CookingProcessor  # Pipecat itself is imported only by voice.pipeline

    async def close_the_page() -> None:
        clock = SetClock()
        talk, _ = started_timer(clock)
        processor = CookingProcessor(talk)
        await processor._watch_timer()  # as after the start's reply is sent
        waiting = processor._timer
        assert waiting is not None and not waiting.done()
        await processor.cleanup()  # the page closed
        await asyncio.sleep(0)
        # Checked here: asyncio.run cancels whatever is left when it ends, which would hide a leak.
        assert waiting.cancelled()

    asyncio.run(close_the_page())


def started_again_on_step_5(clock: SetClock) -> tuple[Conversation, list[Turn], list[object]]:
    """The step 3 timer ended at 27 s, unannounced, when the cook, now on step 5, says "start the
    timer": transcribing finishes at 28 s, before the announcement could run."""
    talk, turns = started_timer(clock)
    talk.session.step = 5
    clock.ns = 28 * S
    talk.speech_started()
    talk.audio(b"\x01\x00" * 160)
    return talk, turns, list(talk.speech_stopped(ended_ns=clock.ns))


def test_an_end_not_yet_announced_is_told_before_the_cooks_reply() -> None:  # AC 6, AC 9
    clock = SetClock()
    talk, turns, events = started_again_on_step_5(clock)
    said = [e.text for e in events if isinstance(e, Said)]
    assert said == [DONE, "Timer started for step 5: 2 minutes. The recipe says 2 to 3 minutes."]
    assert [(t.action, t.timer_step) for t in turns] == [("timer_done", 3), ("timer_start", None)]
    assert {t.recipe for t in turns} == {SCRAMBLED_EGGS.title}  # step 008, AC 18
    assert talk.view()["timer"] == {"step": 5, "left_ms": 120_000}


def test_a_watch_woken_for_an_end_already_told_stops_nothing_and_watches_the_new_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # AC 6, AC 7
    from voice.pipeline import CookingProcessor  # Pipecat itself is imported only by voice.pipeline

    clock = SetClock()
    talk, _, _ = started_again_on_step_5(clock)
    sent: list[object] = []

    async def capture(frame: object, *_args: object) -> None:
        sent.append(frame)

    async def old_watch_wakes() -> None:
        processor = CookingProcessor(talk)
        monkeypatch.setattr(processor, "push_frame", capture)
        await processor._announce()  # the step 3 watch, waking at its end
        assert sent == [], "a reply was stopped, or something said, for an end already told"
        watch = processor._timer
        assert watch is not None and not watch.done(), "nothing watches the step 5 timer"
        await processor.cleanup()

    asyncio.run(old_watch_wakes())
