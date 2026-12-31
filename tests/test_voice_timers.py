"""Several timers in the agent, each end announced in its turn: AC 4, 5, 6 and 20 of step 009
(decision 043). Stand-in speech and a clock the test sets, as in tests/test_voice_waiting.py."""

import asyncio
import time
from collections.abc import Sequence

import pytest

from tests.test_voice_waiting import QUESTION, Kitchen, S, cook

DONE_3 = "The step 3 timer is done."
DONE_5 = "The step 5 timer is done. The recipe says 2 to 3 minutes."


async def start_timer(kitchen: Kitchen, step: int) -> None:
    kitchen.talk.session.step = step
    turns = len(kitchen.turns)
    kitchen.say("Start the timer.")
    await kitchen.logged(turns + 1)


async def both_running(kitchen: Kitchen, step_3_at_s: int) -> None:
    """Step 5's timer is started first, at 0 s, and ends at 120 s; step 3's runs for 20 s."""
    await start_timer(kitchen, 5)
    kitchen.ns = step_3_at_s * S
    await start_timer(kitchen, 3)
    await kitchen.quiet()
    kitchen.page.clear()
    kitchen.turns.clear()


async def both_end_at_once(kitchen: Kitchen) -> int:
    """Both end at 120 s, and step 3's is being heard. Gives when that announcement ends."""
    await both_running(kitchen, step_3_at_s=100)
    kitchen.ns = 120 * S
    await kitchen.logged(1)
    assert kitchen.replies() == [DONE_3]
    return kitchen.ns + kitchen.audio_ns()


def without_sound(kitchen: Kitchen) -> list[tuple[str, str]]:
    return [message for message in kitchen.page if message[0] != "audio"]


def test_a_shorter_timer_started_second_is_announced_on_time(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 4
    async def scene(kitchen: Kitchen) -> None:
        await both_running(kitchen, step_3_at_s=0)
        kitchen.ns = 20 * S - 1
        await kitchen.quiet()
        assert kitchen.replies() == []
        kitchen.ns = 20 * S
        await kitchen.logged(1)
        kitchen.ns = 120 * S
        await kitchen.told(DONE_5)
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3, DONE_5]

    cook(monkeypatch, scene)


def test_two_ends_at_once_are_both_told_in_full(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 5
    async def scene(kitchen: Kitchen) -> None:
        ends = await both_end_at_once(kitchen)
        kitchen.ns = ends - 1
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3]
        kitchen.ns = ends
        await kitchen.told(DONE_5)
        await kitchen.quiet()
        # One "stop", for whatever played before. The page may still be playing the last of the
        # first announcement when the second comes, so another "stop" would clip it.
        assert without_sound(kitchen) == [("stop", ""), ("reply", DONE_3), ("reply", DONE_5)]

    cook(monkeypatch, scene)


def test_an_end_during_an_announcement_waits_for_it(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 5
    async def scene(kitchen: Kitchen) -> None:
        await both_running(kitchen, step_3_at_s=99)
        kitchen.ns = 119 * S
        await kitchen.logged(1)
        ends = kitchen.ns + kitchen.audio_ns()
        assert ends > 120 * S
        kitchen.ns = 120 * S
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3]
        kitchen.ns = ends
        await kitchen.told(DONE_5)
        assert kitchen.page.count(("stop", "")) == 1

    cook(monkeypatch, scene)


def test_a_command_over_an_announcement_tells_the_waiting_end_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # AC 6
    async def scene(kitchen: Kitchen) -> None:
        await both_end_at_once(kitchen)
        kitchen.say("Next.")
        await kitchen.logged(3)
        await kitchen.quiet()
        assert without_sound(kitchen) == [
            ("stop", ""),
            ("reply", DONE_3),
            ("stop", ""),
            ("heard", "Next."),
            ("reply", DONE_5),
            ("reply", kitchen.talk.session.current()),
        ]
        assert [turn.action for turn in kitchen.turns] == ["timer_done", "timer_done", "next"]

    cook(monkeypatch, scene)


@pytest.mark.parametrize("said", ["Good night.", QUESTION])
def test_other_speech_never_cuts_an_announcement(monkeypatch: pytest.MonkeyPatch, said: str) -> None:  # AC 5, AC 6
    async def scene(kitchen: Kitchen) -> None:
        ends = await both_end_at_once(kitchen)
        kitchen.say(said)
        await kitchen.heard(said)
        assert without_sound(kitchen) == [("stop", ""), ("reply", DONE_3), ("heard", said)]
        kitchen.ns = ends
        await kitchen.told(DONE_5)
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3, DONE_5]  # a timer's end drops a question's reply, as before

    cook(monkeypatch, scene)


def test_an_end_told_by_the_cooks_turn_is_not_cut_either(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 5
    async def scene(kitchen: Kitchen) -> None:
        kitchen.talk.session.step = 5
        kitchen.talk.session.start_timer(0)
        kitchen.talk.session.step = 3
        kitchen.talk.session.start_timer(99 * S)
        kitchen.ns = 119 * S  # step 3's has ended, and nothing has announced it yet
        kitchen.page.clear()
        kitchen.say("Next.")
        await kitchen.logged(2)
        kitchen.ns = 120 * S  # step 5's ends while step 3's is being heard
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3, kitchen.talk.session.current()]
        kitchen.ns = 122 * S  # now only the reply to "next" is playing, which an end does stop
        await kitchen.told(DONE_5)
        assert kitchen.page.count(("stop", "")) == 2

    cook(monkeypatch, scene)


def test_a_timer_ending_while_a_command_is_transcribed_cuts_nothing(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 6
    async def scene(kitchen: Kitchen) -> None:
        await both_running(kitchen, step_3_at_s=0)
        hears = kitchen.talk._transcriber.transcribe

        def slowly(pcm: bytes, names: Sequence[str] = ()) -> str:
            kitchen.ns = 20 * S  # step 3's ends as the command is being transcribed
            time.sleep(0.05)  # time enough for the timer's watch to wake
            return hears(pcm, names)

        monkeypatch.setattr(kitchen.talk._transcriber, "transcribe", slowly)
        kitchen.say("Next.")
        await kitchen.logged(2)
        await kitchen.quiet()
        told = [("stop", ""), ("heard", "Next."), ("reply", DONE_3), ("reply", kitchen.talk.session.current())]
        assert without_sound(kitchen) == told

    cook(monkeypatch, scene)


@pytest.mark.parametrize(
    ("said", "then"),
    [("Stop the step five timer.", ["The step 5 timer is stopped."]), ("Good night.", []), ("", [])],
)
def test_a_timer_ending_while_the_cook_speaks_waits_for_them(
    monkeypatch: pytest.MonkeyPatch, said: str, then: list[str]
) -> None:  # AC 29
    async def scene(kitchen: Kitchen) -> None:
        await both_running(kitchen, step_3_at_s=0)
        kitchen.ns = 19 * S
        await kitchen.starts_speaking()
        kitchen.ns = 22 * S  # step 3's ended at 20 s
        await kitchen.quiet()
        assert kitchen.replies() == []
        await kitchen.stops_speaking(said)
        await kitchen.logged(1 + bool(said))
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3, *then]
        assert kitchen.page.count(("stop", "")) == 1  # nothing cuts the announcement

    cook(monkeypatch, scene)


def test_stop_after_a_start_said_over_an_end_stops_the_new_timer(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 8
    async def scene(kitchen: Kitchen) -> None:
        await start_timer(kitchen, 3)
        await kitchen.quiet()
        kitchen.talk.session.step = 5
        await kitchen.starts_speaking()
        kitchen.ns = 21 * S  # step 3's ended at 20 s
        await kitchen.stops_speaking("Start the timer.")
        await kitchen.logged(3)
        await kitchen.quiet()
        assert DONE_3 in kitchen.replies()
        kitchen.ns = 30 * S
        kitchen.say("Stop the timer.")
        await kitchen.logged(4)
        assert kitchen.replies()[-1] == "The step 5 timer is stopped."

    cook(monkeypatch, scene)


def test_speech_that_never_stops_holds_an_end_for_5_seconds(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 29
    async def scene(kitchen: Kitchen) -> None:
        await both_running(kitchen, step_3_at_s=0)
        await kitchen.starts_speaking()  # a television
        kitchen.ns = 25 * S - 1
        await kitchen.quiet()
        assert kitchen.replies() == []
        kitchen.ns = 25 * S
        await kitchen.told(DONE_3)

    cook(monkeypatch, scene)


def test_a_stopped_timer_is_never_announced(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 9, AC 19
    async def scene(kitchen: Kitchen) -> None:
        await both_running(kitchen, step_3_at_s=0)
        kitchen.say("Stop the step three timer.")
        await kitchen.logged(1)
        await kitchen.quiet()
        kitchen.page.clear()
        kitchen.ns = 60 * S
        await kitchen.quiet()
        assert kitchen.page == []  # not even a "stop"
        kitchen.ns = 120 * S
        await kitchen.logged(2)
        assert [turn.reply for turn in kitchen.turns] == ["The step 3 timer is stopped.", DONE_5]

    cook(monkeypatch, scene)


def test_stop_said_over_an_announcement_quiets_it_and_no_more(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 10
    async def scene(kitchen: Kitchen) -> None:
        await both_running(kitchen, step_3_at_s=0)
        kitchen.ns = 20 * S
        await kitchen.logged(1)
        kitchen.say("Stop the timer.")
        await kitchen.logged(2)
        assert kitchen.page.count(("stop", "")) == 2
        assert kitchen.replies()[-1] == "The step 3 timer is already done. The step 5 timer is still running."
        await kitchen.quiet()
        kitchen.ns = 120 * S
        await kitchen.told(DONE_5)

    cook(monkeypatch, scene)


def test_closing_the_page_ends_every_timer(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 20
    async def scene(kitchen: Kitchen) -> None:
        others = asyncio.all_tasks()
        await both_end_at_once(kitchen)
        kitchen.talk.session.start_timer(kitchen.ns)  # a third one, running
        await kitchen.processor.cleanup()
        assert asyncio.all_tasks() - others <= {asyncio.current_task()}, "a task is left running"
        kitchen.ns = 3600 * S
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3]
        assert [turn.reply for turn in kitchen.turns] == [DONE_3]

    cook(monkeypatch, scene)


def test_a_question_never_speaks_before_an_end_that_is_due(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 5
    """Both wait for the reply playing to finish. Here the end is slow to notice that it has."""

    async def scene(kitchen: Kitchen) -> None:
        await start_timer(kitchen, 3)
        announce = kitchen.processor._announce

        async def late() -> None:
            await kitchen.quiet()
            await announce()

        monkeypatch.setattr(kitchen.processor, "_announce", late)
        kitchen.ns = 19 * S
        kitchen.say("Repeat.")
        await kitchen.logged(2)
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        kitchen.page.clear()
        kitchen.ns = 60 * S  # the reply has played, and step 3's timer ended at 20 s
        await kitchen.told(DONE_3)
        await kitchen.quiet()
        assert kitchen.replies() == [DONE_3]

    cook(monkeypatch, scene)
