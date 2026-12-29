"""What the step page is sent: the current step and the timer with its own step, on the start,
every reply, and the timer's start and end. AC 8 of step 003. Pure: stand-in speech, a clock the
test sets; the page itself is a manual check."""

import asyncio
import json
from typing import Any

import pytest

from cooking.recipe import SCRAMBLED_EGGS
from tests.standins import StandInSynthesizer, StandInTranscriber
from voice.conversation import Conversation, Said
from voice.pipeline import CookingProcessor, WireSerializer  # Pipecat itself is imported only by voice.pipeline

S, MS = 1_000_000_000, 1_000_000
STEP_2 = "Step 2 of 6: " + SCRAMBLED_EGGS.steps[1]
STEP_3 = "Step 3 of 6: " + SCRAMBLED_EGGS.steps[2]
STEP_4 = "Step 4 of 6: " + SCRAMBLED_EGGS.steps[3]


class SetClock:
    def __init__(self) -> None:
        self.ns = 0

    def __call__(self) -> int:
        return self.ns


def say(talk: Conversation, heard: str) -> None:
    talk._transcriber = StandInTranscriber(heard)  # what the cook says next
    talk.speech_started()
    talk.audio(b"\x01\x00" * 160)
    list(talk.speech_stopped(ended_ns=0))


def talk_on_step_3() -> tuple[Conversation, SetClock]:
    clock = SetClock()
    talk = Conversation(StandInTranscriber(), StandInSynthesizer(), lambda _turn: None, clock_ns=clock)
    list(talk.greeting())
    say(talk, "next")
    say(talk, "next")
    return talk, clock


def test_the_start_shows_step_1_and_no_timer() -> None:  # AC 8
    talk = Conversation(StandInTranscriber(), StandInSynthesizer(), lambda _turn: None, clock_ns=SetClock())
    list(talk.greeting())
    assert talk.view() == {"step": 1, "total": 6, "step_text": "Step 1 of 6: " + SCRAMBLED_EGGS.steps[0], "timer": None}


def test_a_running_timer_shows_its_step_and_time_left() -> None:  # AC 8
    talk, clock = talk_on_step_3()
    clock.ns = 7 * S
    say(talk, "start the timer")
    clock.ns = 13 * S + 500 * MS
    assert talk.view() == {"step": 3, "total": 6, "step_text": STEP_3, "timer": {"step": 3, "left_ms": 13_500}}


def test_on_another_step_the_timer_keeps_its_own() -> None:  # AC 8
    talk, clock = talk_on_step_3()
    say(talk, "start the timer")
    say(talk, "next")
    view = talk.view()
    assert (view["step"], view["step_text"]) == (4, STEP_4)
    assert view["timer"] == {"step": 3, "left_ms": 20_000}


def test_an_ended_timer_shows_done_until_another_starts() -> None:  # AC 8
    talk, clock = talk_on_step_3()
    say(talk, "start the timer")
    say(talk, "next")
    clock.ns = 20 * S
    list(talk.timer_end())
    assert talk.view()["timer"] == {"step": 3, "done": True}
    say(talk, "back")
    assert talk.view()["timer"] == {"step": 3, "done": True}
    clock.ns = 30 * S
    say(talk, "start the timer")
    assert talk.view()["timer"] == {"step": 3, "left_ms": 20_000}


@pytest.mark.parametrize(
    ("heard", "kind", "replies"),
    [
        ("Next.", "command", [STEP_2]),
        ("How long do I cook it for?", "question", ["I didn't understand that question."]),
        ("How much flour?", "question", ["I didn't find that ingredient."]),
        ("How much does it cost?", "other", []),
    ],
)
def test_the_page_is_told_which_kind_was_heard(  # Step 005, AC 8
    monkeypatch: pytest.MonkeyPatch, heard: str, kind: str, replies: list[str]
) -> None:
    talk = Conversation(StandInTranscriber(heard), StandInSynthesizer(), lambda _turn: None)
    sent: list[dict[str, Any]] = []

    async def capture(frame: Any, *_args: Any) -> None:
        on_the_wire = await WireSerializer().serialize(frame)  # as the page gets it
        if isinstance(on_the_wire, str):
            sent.append(json.loads(on_the_wire))

    async def nothing() -> None:
        return

    async def send_a_turn() -> None:
        processor = CookingProcessor(talk)
        monkeypatch.setattr(processor, "push_frame", capture)
        monkeypatch.setattr(processor, "broadcast_interruption", nothing)
        talk.speech_started()
        talk.audio(b"\x01\x00" * 160)
        processor._start_turn(talk.speech_stopped(ended_ns=0))  # its own task, as the pipeline runs it
        await asyncio.gather(*processor._turns)
        await processor.cleanup()

    asyncio.run(asyncio.wait_for(send_a_turn(), timeout=10))
    shown = [m for m in sent if m["type"] != "stop"]
    assert shown[0] == {"type": "heard", "text": heard, "kind": kind}
    assert [m["text"] for m in shown[1:]] == replies


def test_every_reply_sent_to_the_page_carries_the_view(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 8
    talk, clock = talk_on_step_3()
    say(talk, "start the timer")
    sent: list[dict[str, Any]] = []

    async def capture(frame: Any, *_args: Any) -> None:
        if hasattr(frame, "message"):
            sent.append(frame.message)

    async def send_a_reply() -> None:
        processor = CookingProcessor(talk)
        monkeypatch.setattr(processor, "push_frame", capture)
        await processor._push_event(Said("Timer started for step 3: 20 seconds."))
        await processor.cleanup()

    asyncio.run(send_a_reply())
    (reply,) = [m for m in sent if m["type"] == "reply"]
    assert reply == {"type": "reply", "text": "Timer started for step 3: 20 seconds.", **talk.view()}
    assert reply["timer"] == {"step": 3, "left_ms": 20_000}
