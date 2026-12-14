"""A reply cut short by the page closing is still logged, before the agent lets the page go: AC 13
of step 003 (decision 008). Stand-in speech, no model; the processor's frames go nowhere."""

import asyncio
import time
from typing import Any

import pytest

from cooking.turnlog import Turn
from tests.standins import StandInSynthesizer, StandInTranscriber
from voice.conversation import Conversation
from voice.pipeline import CookingProcessor  # Pipecat itself is imported only by voice.pipeline

S = 1_000_000_000


async def never_sent(_frame: Any, *_args: Any) -> None:
    """A page that stops taking frames: whatever is being sent waits here until cancelled."""
    await asyncio.Event().wait()


def conversation(heard: str, turns: list[Turn], clock: list[int]) -> Conversation:
    return Conversation(StandInTranscriber(heard), StandInSynthesizer(), turns.append, clock_ns=lambda: clock[0])


async def close_mid_reply(talk: Conversation, monkeypatch: pytest.MonkeyPatch, events: Any) -> None:
    processor = CookingProcessor(talk)
    monkeypatch.setattr(processor, "push_frame", never_sent)
    processor._reply = asyncio.create_task(processor._send(events))  # as the pipeline starts a reply
    await asyncio.sleep(0.2)  # the reply is now waiting on the page
    assert not processor._reply.done()
    await processor.cleanup()  # the page closed


def test_a_reply_cut_short_by_closing_the_page_is_logged(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 13
    turns: list[Turn] = []
    talk = conversation("next", turns, [0])
    talk.speech_started()
    talk.audio(b"\x01\x00" * 160)
    asyncio.run(close_mid_reply(talk, monkeypatch, talk.speech_stopped(ended_ns=0)))
    assert [(t.input, t.action, t.source) for t in turns] == [("next", "next", "voice")]


def test_an_announcement_cut_short_by_closing_the_page_is_logged(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 13
    turns: list[Turn] = []
    clock = [0]
    talk = conversation("start the timer", turns, clock)
    talk.session.step = 3
    talk.speech_started()
    talk.audio(b"\x01\x00" * 160)
    list(talk.speech_stopped(ended_ns=0))
    clock[0] = 20 * S
    asyncio.run(close_mid_reply(talk, monkeypatch, talk.timer_end()))
    assert [(t.action, t.source) for t in turns] == [("timer_start", "voice"), ("timer_done", "timer")]


def test_a_turn_closed_mid_way_as_the_pipeline_starts_it_is_logged(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 13
    # Started as the pipeline starts a turn when speech stops, not by the test: the page closes
    # before the turn is answered, while it isn't yet the reply being played.
    turns: list[Turn] = []
    # The agent's own clock: the pipeline times the end of speech on it.
    talk = Conversation(StandInTranscriber("next"), StandInSynthesizer(), turns.append)

    async def close_mid_turn() -> None:
        processor = CookingProcessor(talk)
        monkeypatch.setattr(processor, "push_frame", never_sent)
        talk.speech_started()
        talk.audio(b"\x01\x00" * 160)
        processor._start_turn(talk.speech_stopped(ended_ns=time.perf_counter_ns()))
        await asyncio.sleep(0.2)  # the turn is now waiting on the page
        await processor.cleanup()  # the page closed
        assert [(t.input, t.action) for t in turns] == [("next", "next")], "not logged when cleanup returned"

    asyncio.run(close_mid_turn())
