"""A question's reply waits for the one playing: step 005, AC 6 and 7 (decision 028). Stand-in speech
and a clock the test sets, so nothing here waits for real audio to play."""

import asyncio
from collections.abc import Awaitable, Callable, Sequence
from typing import Any

import pytest
from loguru import logger

from cooking.turnlog import Turn
from tests.standins import STAND_IN_RATE, StandInSynthesizer
from voice.conversation import Conversation
from voice.pipeline import CookingProcessor  # Pipecat itself is imported only by voice.pipeline

S = 1_000_000_000
QUESTION = "How long do I cook it for?"
NOT_UNDERSTOOD = "I didn't understand that question."
NOT_FOUND = "I didn't find that ingredient."


class Hears:
    """Hears each of `texts` in turn."""

    def __init__(self) -> None:
        self.texts: list[str] = []

    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        return self.texts.pop(0) if pcm else ""


class Kitchen:
    """A cook, the agent's processor and its page, with every message and the audio in order."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.ns = 0
        self.turns: list[Turn] = []
        self.page: list[tuple[str, str]] = []
        self.taking_audio = asyncio.Event()
        self.taking_audio.set()
        self._hears = Hears()
        self.talk = Conversation(self._hears, StandInSynthesizer(), self.turns.append, clock_ns=lambda: self.ns)
        self.processor = CookingProcessor(self.talk, sleep=self._sleep)
        monkeypatch.setattr(self.processor, "push_frame", self._take)
        monkeypatch.setattr(self.processor, "broadcast_interruption", self._nothing)

    async def _nothing(self) -> None:
        return

    async def _sleep(self, seconds: float) -> None:
        end = self.ns + seconds * S
        while self.ns < end:
            await asyncio.sleep(0.001)

    async def _take(self, frame: Any, *_args: Any) -> None:
        if hasattr(frame, "message"):
            self.page.append((frame.message["type"], frame.message.get("text", "")))
        else:
            await self.taking_audio.wait()
            self.page.append(("audio", str(len(frame.audio))))

    def start(self) -> None:
        self.processor._reply = asyncio.create_task(self.processor._send(self.talk.greeting()))

    def say(self, text: str) -> None:
        self._hears.texts.append(text)
        self.talk.speech_started()
        self.talk.audio(b"\x01\x00" * 160)
        self.processor._start_turn(self.talk.speech_stopped(ended_ns=self.ns))

    async def starts_speaking(self) -> None:
        await self.processor.speech_started()

    async def stops_speaking(self, text: str) -> None:
        """Ends what `starts_speaking` began, as the voice detection reports it."""
        self._hears.texts.append(text)
        self.talk.audio(b"\x01\x00" * 160)
        await self.processor.speech_stopped()

    async def until(self, happened: Callable[[], bool]) -> None:
        async with asyncio.timeout(5):
            while not happened():
                await asyncio.sleep(0.001)

    async def heard(self, text: str) -> None:
        await self.until(lambda: ("heard", text) in self.page)
        await asyncio.sleep(0.03)  # time enough for a reply that wrongly doesn't wait

    async def quiet(self) -> None:
        """Time enough for anything that is going to be sent."""
        await asyncio.sleep(0.03)

    async def told(self, text: str) -> None:
        await self.until(lambda: text in self.replies())

    async def logged(self, count: int) -> None:
        await self.until(lambda: len(self.turns) == count)

    def replies(self) -> list[str]:
        return [text for kind, text in self.page if kind == "reply"]

    def audio_ns(self) -> int:
        """How long the audio sent so far takes to play."""
        return sum(int(size) for kind, size in self.page if kind == "audio") * S // (2 * STAND_IN_RATE)

    def log(self) -> list[tuple[str, str]]:
        return [(turn.action, turn.reply) for turn in self.turns]


def cook(monkeypatch: pytest.MonkeyPatch, scene: Callable[[Kitchen], Awaitable[None]]) -> None:
    """Runs `scene` with the recipe's start sent to the page and still playing."""

    async def run() -> None:
        kitchen = Kitchen(monkeypatch)
        kitchen.start()
        assert kitchen.processor._reply is not None
        await kitchen.processor._reply
        assert kitchen.audio_ns() > 5 * S
        try:
            await scene(kitchen)
        finally:
            await kitchen.processor.cleanup()

    asyncio.run(asyncio.wait_for(run(), timeout=10))  # a fault fails the test, never hangs it


def test_a_questions_reply_waits_until_the_one_playing_ends(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 6
    async def scene(kitchen: Kitchen) -> None:
        ends = kitchen.audio_ns()
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        kitchen.ns = ends - 1
        await asyncio.sleep(0.03)
        assert len(kitchen.replies()) == 1, "the question's reply came before the start had played"
        kitchen.ns = ends
        await kitchen.told(NOT_UNDERSTOOD)
        await kitchen.logged(1)
        assert ("stop", "") not in kitchen.page
        assert kitchen.log() == [("not_understood", NOT_UNDERSTOOD)]

    cook(monkeypatch, scene)


def test_it_waits_for_a_reply_still_being_made(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 6: audio never mixes
    async def run() -> None:
        kitchen = Kitchen(monkeypatch)
        kitchen.taking_audio.clear()
        kitchen.start()
        await kitchen.until(lambda: len(kitchen.replies()) == 1)
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        kitchen.ns = 3600 * S  # the wait is for the reply to be made, not only for time to pass
        await asyncio.sleep(0.03)
        assert len(kitchen.replies()) == 1
        start = kitchen.processor._reply
        assert start is not None
        kitchen.taking_audio.set()
        await start
        kitchen.ns *= 2
        await kitchen.told(NOT_UNDERSTOOD)
        await kitchen.logged(1)
        at = kitchen.page.index(("reply", NOT_UNDERSTOOD))
        assert [kind for kind, _ in kitchen.page[at + 1 :]] == ["audio"], "the start's audio came after"
        await kitchen.processor.cleanup()

    asyncio.run(asyncio.wait_for(run(), timeout=10))  # a fault fails the test, never hangs it


def test_with_nothing_playing_it_is_told_at_once(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 6
    async def scene(kitchen: Kitchen) -> None:
        kitchen.ns = kitchen.audio_ns()
        kitchen.say("How much flour?")
        await kitchen.told(NOT_FOUND)

    cook(monkeypatch, scene)


def test_a_command_drops_the_waiting_reply(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 7
    async def scene(kitchen: Kitchen) -> None:
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        kitchen.say("Next.")
        await kitchen.logged(2)
        kitchen.ns = 3600 * S
        await asyncio.sleep(0.03)
        assert ("stop", "") in kitchen.page
        assert NOT_UNDERSTOOD not in kitchen.replies() and len(kitchen.replies()) == 2
        assert kitchen.log()[0] == ("not_understood", "") and kitchen.log()[1][0] == "next"
        assert len(kitchen.log()) == 2

    cook(monkeypatch, scene)


def test_a_command_also_drops_a_question_that_is_replacing_another(
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # AC 7: no moment in the change of place is left unguarded
    async def scene(kitchen: Kitchen) -> None:
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        closing, may_close = asyncio.Event(), asyncio.Event()
        on_thread = kitchen.processor._on_thread

        async def slow_to_close(call: Any, *args: Any) -> Any:
            if getattr(call, "__name__", "") == "close" and not closing.is_set():
                closing.set()
                await may_close.wait()
            return await on_thread(call, *args)

        monkeypatch.setattr(kitchen.processor, "_on_thread", slow_to_close)
        kitchen.say("How much flour?")
        try:
            await closing.wait()  # the first question is being dropped for the second
            kitchen.say("Next.")
            await asyncio.sleep(0.03)
        finally:  # a failure too: the cleanup waits for this close, and would hang
            may_close.set()
        await kitchen.logged(3)
        kitchen.ns = 3600 * S
        await asyncio.sleep(0.03)
        assert NOT_FOUND not in kitchen.replies() and NOT_UNDERSTOOD not in kitchen.replies()
        assert sorted(kitchen.log())[1:] == [("not_found", ""), ("not_understood", "")]

    cook(monkeypatch, scene)


def test_the_timers_end_drops_the_waiting_reply(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 7
    async def scene(kitchen: Kitchen) -> None:
        kitchen.talk.session.step = 3
        kitchen.talk.session.start_timer(-15 * S)  # 20 seconds long, so it ends at 5 s
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        kitchen.ns = 5 * S  # the start is still playing
        await asyncio.create_task(kitchen.processor._announce())  # its own task, as the timer's watch is
        kitchen.ns = 3600 * S
        await asyncio.sleep(0.03)
        assert kitchen.replies()[1:] == ["The step 3 timer is done."]
        assert kitchen.log() == [("not_understood", ""), ("timer_done", "The step 3 timer is done.")]

    cook(monkeypatch, scene)


def test_it_waits_for_a_reply_that_began_long_after_the_start(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 6
    async def scene(kitchen: Kitchen) -> None:
        kitchen.ns = 60 * S  # the start ended long ago
        before = kitchen.audio_ns()
        kitchen.say("Next.")
        await kitchen.logged(1)
        ends = kitchen.ns + kitchen.audio_ns() - before
        kitchen.ns += S
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        assert NOT_UNDERSTOOD not in kitchen.replies()
        kitchen.ns = ends
        await kitchen.told(NOT_UNDERSTOOD)

    cook(monkeypatch, scene)


def test_it_does_not_wait_for_audio_that_a_command_dropped(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 6
    async def scene(kitchen: Kitchen) -> None:
        before = kitchen.audio_ns()
        kitchen.say("Next.")  # over the start, most of which is dropped
        await kitchen.logged(1)
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        assert NOT_UNDERSTOOD not in kitchen.replies()
        kitchen.ns = kitchen.audio_ns() - before  # the length of the reply to "next" alone
        await kitchen.told(NOT_UNDERSTOOD)

    cook(monkeypatch, scene)


def test_a_question_waits_for_an_earlier_questions_reply(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 6
    async def scene(kitchen: Kitchen) -> None:
        kitchen.ns = kitchen.audio_ns()
        kitchen.taking_audio.clear()
        kitchen.say(QUESTION)
        await kitchen.told(NOT_UNDERSTOOD)  # its audio is still being made
        kitchen.say("How much flour?")
        await kitchen.heard("How much flour?")
        assert NOT_FOUND not in kitchen.replies()
        kitchen.taking_audio.set()
        await kitchen.logged(1)
        kitchen.ns = 3600 * S
        await kitchen.logged(2)
        told = kitchen.page[kitchen.page.index(("reply", NOT_UNDERSTOOD)) :]
        assert [kind for kind, _ in told] == ["reply", "heard", "audio", "reply", "audio"]

    cook(monkeypatch, scene)


def test_a_command_stops_a_questions_reply(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 7
    async def scene(kitchen: Kitchen) -> None:
        kitchen.ns = kitchen.audio_ns()
        kitchen.taking_audio.clear()
        kitchen.say(QUESTION)
        await kitchen.told(NOT_UNDERSTOOD)  # its audio is still being made
        kitchen.say("Next.")
        await kitchen.until(lambda: ("stop", "") in kitchen.page)
        kitchen.taking_audio.set()
        await kitchen.logged(2)
        await asyncio.sleep(0.03)
        after = kitchen.page[kitchen.page.index(("stop", "")) :]
        next_reply = [str(len(pcm)) for pcm in StandInSynthesizer().synthesize(kitchen.replies()[-1])]
        assert [size for kind, size in after if kind == "audio"] == next_reply

    cook(monkeypatch, scene)


def test_how_long_is_left_is_answered_over_a_reply(monkeypatch: pytest.MonkeyPatch) -> None:  # Step 009, AC 7
    async def scene(kitchen: Kitchen) -> None:
        kitchen.say("How long is left?")  # over the start, which is still playing
        await kitchen.logged(1)
        assert kitchen.replies()[1:] == ["No timer is running."]
        assert ("stop", "") in kitchen.page

    cook(monkeypatch, scene)


def test_a_newer_question_takes_the_waiting_ones_place(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 7
    async def scene(kitchen: Kitchen) -> None:
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        kitchen.say("How much flour?")
        await kitchen.heard("How much flour?")
        kitchen.ns = kitchen.audio_ns()
        await kitchen.told(NOT_FOUND)
        await kitchen.logged(2)
        assert NOT_UNDERSTOOD not in kitchen.replies()
        assert kitchen.log() == [("not_understood", ""), ("not_found", NOT_FOUND)]

    cook(monkeypatch, scene)


def test_other_speech_leaves_the_waiting_reply_alone(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 5, AC 6
    async def scene(kitchen: Kitchen) -> None:
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)
        kitchen.say("Good night.")
        await kitchen.heard("Good night.")
        kitchen.ns = kitchen.audio_ns()
        await kitchen.told(NOT_UNDERSTOOD)
        assert ("stop", "") not in kitchen.page

    cook(monkeypatch, scene)


def test_a_timer_that_ended_while_the_question_was_said_is_told_at_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # AC 7: the end is never lost with a dropped question, nor kept waiting
    async def scene(kitchen: Kitchen) -> None:
        kitchen.talk.session.step = 3
        kitchen.talk.session.start_timer(-15 * S)
        kitchen.ns = 5 * S  # ended, and not yet announced
        kitchen.say(QUESTION)
        await kitchen.logged(2)
        assert ("stop", "") in kitchen.page
        assert kitchen.replies()[1:] == ["The step 3 timer is done.", NOT_UNDERSTOOD]

    cook(monkeypatch, scene)


def test_a_timer_that_ended_during_other_speech_is_told_at_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # Step 003, AC 7: the end stops a reply, whatever was being said
    async def scene(kitchen: Kitchen) -> None:
        kitchen.talk.session.step = 3
        kitchen.talk.session.start_timer(-15 * S)
        kitchen.ns = 5 * S
        kitchen.say("Good night.")
        await kitchen.logged(2)
        assert kitchen.page.index(("stop", "")) < kitchen.page.index(("reply", "The step 3 timer is done."))
        assert kitchen.log() == [("timer_done", "The step 3 timer is done."), ("unknown", "")]

    cook(monkeypatch, scene)


def test_closing_the_page_logs_the_question_still_waiting(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 7
    kitchens: list[Kitchen] = []

    async def scene(kitchen: Kitchen) -> None:
        kitchens.append(kitchen)
        kitchen.say(QUESTION)
        await kitchen.heard(QUESTION)

    cook(monkeypatch, scene)
    assert kitchens[0].log() == [("not_understood", "")]


def test_the_log_gives_how_long_a_command_took_to_stop_a_reply(  # step 010, AC 7
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lines: list[str] = []
    sink = logger.add(lambda message: lines.append(message.record["message"]), level="INFO")

    async def scene(kitchen: Kitchen) -> None:
        transcribe = kitchen._hears.transcribe

        def slowly(pcm: bytes, names: Sequence[str] = ()) -> str:
            kitchen.ns += 450_000_000
            return transcribe(pcm, names)

        monkeypatch.setattr(kitchen._hears, "transcribe", slowly)
        kitchen.talk.session.step = 3  # its timer runs for 20 seconds
        kitchen.ns = S
        await kitchen.starts_speaking()
        await kitchen.stops_speaking("Start the timer.")
        await kitchen.logged(1)
        started = kitchen.ns
        kitchen.ns = started + 17 * S
        await kitchen.starts_speaking()
        await kitchen.stops_speaking("Repeat.")
        await kitchen.logged(2)
        kitchen.ns = started + 20 * S  # the timer ends while the step is still read
        assert kitchen.processor.playing()
        await kitchen.logged(3)

    try:
        cook(monkeypatch, scene)
    finally:
        logger.remove(sink)
    assert [line for line in lines if line.startswith("reply stopped")] == [
        "reply stopped: a command was heard, 1.25 s after it ended",  # the 0.8 s pause, then 0.45 s
        "reply stopped: a timer ended",
    ]


def test_the_log_gives_no_stop_when_nothing_was_playing(monkeypatch: pytest.MonkeyPatch) -> None:  # step 010, AC 7
    lines: list[str] = []
    sink = logger.add(lambda message: lines.append(message.record["message"]), level="INFO")

    async def scene(kitchen: Kitchen) -> None:
        await kitchen.quiet()
        kitchen.ns += 60 * S  # whatever was said has long ended
        assert not kitchen.processor.playing()
        await kitchen.starts_speaking()
        await kitchen.stops_speaking("Next.")
        await kitchen.logged(1)

    try:
        cook(monkeypatch, scene)
    finally:
        logger.remove(sink)
    assert [line for line in lines if line.startswith("reply stopped")] == []
