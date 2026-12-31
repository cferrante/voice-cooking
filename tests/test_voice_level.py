"""The microphone's level and messages on their way to the page, and the agent's log line: step 006,
AC 1, 2, 8 and 11. With no speech model: made-up readings, or the running agent with stand-in
speech and a detector told to take any sound for speech."""

import asyncio
import json
import time
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path
from typing import Any

import pytest
from loguru import logger

from tests.standins import StandInSynthesizer, StandInTranscriber
from tests.test_voice_agent import Listening, Loader, page, run_agent
from tests.test_voice_detector import noise, silence
from voice.conversation import Conversation
from voice.microphone import NO_SOUND, OWN_VOICE, READING_S, TOO_QUIET, Reading
from voice.pipeline import CookingProcessor, Detector, MicrophoneWatch

SILENCE = Reading(speech=False, level=0.0, silent=True, hearing=False, limit=0.6)
ROOM = Reading(speech=False, level=0.4512345, silent=False, hearing=False, limit=0.6)
QUIET = Reading(speech=True, level=0.534, silent=False, hearing=False, limit=0.6)
HEARD = Reading(speech=True, level=0.8, silent=False, hearing=True, limit=0.6)


@pytest.fixture
def agent_log() -> Iterator[list[str]]:
    lines: list[str] = []
    sink = logger.add(lambda message: lines.append(message.record["message"]), level="INFO")
    yield lines
    logger.remove(sink)


def sent(
    parts: list[tuple[Reading, float]], playing: Callable[[], bool] = lambda: False, earphones: bool | None = None
) -> list[dict[str, Any]]:
    """What the page is sent for `parts`, each a reading and how many seconds of it, told from
    another thread as the detector does. With `earphones`, how the box is set, the page has just begun
    to play the first reply."""
    messages: list[dict[str, Any]] = []

    async def send(frame: Any) -> None:
        messages.append(frame.message)

    async def scene() -> None:
        watch = MicrophoneWatch(send, playing)
        task = asyncio.create_task(watch.run())
        await asyncio.sleep(0)  # it is running before the first reading comes
        if earphones is not None:
            watch.reply_heard(earphones=earphones, echo_cancellation=not earphones)

        def tell() -> None:
            for reading, seconds in parts:
                for _ in range(round(seconds / READING_S)):
                    watch.tell(reading)

        await asyncio.to_thread(tell)
        await asyncio.sleep(0.05)
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    asyncio.run(asyncio.wait_for(scene(), timeout=10))
    return messages


def told(messages: list[dict[str, Any]]) -> list[str]:
    return [m["text"] for m in messages if m["type"] == "microphone"]


def test_the_level_and_the_limit_are_sent_at_least_five_times_a_second() -> None:  # AC 1
    levels = [m for m in sent([(ROOM, 10)]) if m["type"] == "level"]
    assert 50 <= len(levels) <= 110
    assert levels[0] == {"type": "level", "level": 0.451, "limit": 0.6}


def test_a_message_is_sent_when_it_changes() -> None:  # AC 2, 3, 4, 5
    parts = [(SILENCE, 8.0), (ROOM, 1.0), (QUIET, 0.5), (ROOM, 1.0), (HEARD, 0.5), (ROOM, 1.0)]
    assert told(sent(parts)) == [NO_SOUND, "", TOO_QUIET, ""]


def test_the_level_is_sent_but_no_message_while_a_reply_plays() -> None:  # AC 8
    messages = sent([(SILENCE, 8.0), (QUIET, 0.5), (ROOM, 1.0)], playing=lambda: True)
    assert told(messages) == [] and len(messages) > 40


def test_each_stretch_of_speech_is_one_log_line(agent_log: list[str]) -> None:  # AC 11
    sent([(QUIET, 0.5), (ROOM, 1.0), (HEARD, 0.5), (ROOM, 1.0)])
    assert [line for line in agent_log if line.startswith("microphone: speech")] == [
        "microphone: speech not heard, highest level 0.53, limit 0.60",
        "microphone: speech heard, highest level 0.80, limit 0.60",
    ]


def test_each_message_shown_or_cleared_is_one_log_line(agent_log: list[str]) -> None:  # AC 11
    sent([(SILENCE, 6.0), (ROOM, 6.0), (QUIET, 0.5), (ROOM, 1.0), (HEARD, 0.5)])
    assert [line for line in agent_log if line.startswith("microphone: message")] == [
        "microphone: message shown, no sound, level 0.00",
        "microphone: message cleared, no sound, level 0.45",
        "microphone: message shown, too quiet, level 0.45",
        "microphone: message cleared, too quiet, level 0.80",
    ]


@pytest.mark.parametrize("failures", [1, 1000])
def test_a_level_that_fails_to_go_is_logged_once_and_the_rest_still_go(  # AC 1
    agent_log: list[str], failures: int
) -> None:
    tried = 0

    async def send(_frame: Any) -> None:
        nonlocal tried
        tried += 1
        if tried <= failures:
            raise RuntimeError("the page is gone")

    async def scene() -> None:
        watch = MicrophoneWatch(send, lambda: False)
        task = asyncio.create_task(watch.run())
        await asyncio.sleep(0)
        for _ in range(30):
            watch.tell(ROOM)
        await asyncio.sleep(0.05)
        assert not task.done()
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    asyncio.run(asyncio.wait_for(scene(), timeout=10))
    assert tried == 10
    assert agent_log == ["microphone: a level or message couldn't be sent"]


def test_the_level_task_ends_with_the_session() -> None:
    async def scene() -> None:
        processor = CookingProcessor(Conversation(StandInTranscriber(), StandInSynthesizer(), lambda _turn: None))
        processor._watching = task = asyncio.create_task(processor.microphone.run())
        await asyncio.sleep(0)
        await processor.cleanup()
        assert task.done()

    asyncio.run(asyncio.wait_for(scene(), timeout=10))


def test_a_reply_counts_as_playing_until_its_audio_ends(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 8
    now = 0
    talk = Conversation(StandInTranscriber(), StandInSynthesizer(), lambda _turn: None, clock_ns=lambda: now)

    async def nothing(*_args: Any) -> None:
        return

    async def scene() -> None:
        nonlocal now
        processor = CookingProcessor(talk)
        monkeypatch.setattr(processor, "push_frame", nothing)
        assert not processor.playing()
        processor._reply = asyncio.create_task(processor._send(talk.greeting()))
        assert processor.playing()  # being made, with no audio sent yet
        await processor._reply
        assert processor.playing()  # all sent, still playing
        now = processor._playing_until - 1
        assert processor.playing()
        now += 1
        assert not processor.playing()
        await processor.cleanup()

    asyncio.run(asyncio.wait_for(scene(), timeout=10))


class SlowTranscriber(StandInTranscriber):
    """Takes a second and a half, and keeps when it began and ended."""

    def __init__(self) -> None:
        super().__init__("Lovely weather.")
        self.began = self.ended = 0.0

    def transcribe(self, pcm: bytes, names: Sequence[str] = ()) -> str:
        self.began = time.monotonic()
        time.sleep(1.5)
        self.ended = time.monotonic()
        return super().transcribe(pcm)


def test_the_level_keeps_coming_while_speech_is_turned_into_text(  # AC 1, 11
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent_log: list[str]
) -> None:
    pipecats_own: Any = Detector.__bases__[0]
    monkeypatch.setattr(pipecats_own, "voice_confidence", lambda _self, pcm: float(any(pcm)))  # any sound is speech
    transcriber = SlowTranscriber()
    for port in run_agent(Loader(lambda: (transcriber, StandInSynthesizer())), tmp_path / "turns.jsonl"):
        with page(port) as ws:
            listening = Listening(ws)
            listening.wait_for("reply")
            listening.say_at_pace(noise(1, -20) + silence(3.5))
            listening.wait_for("heard", timeout=20)
    during = [at for at, m in listening.messages if m["type"] == "level" and transcriber.began < at < transcriber.ended]
    assert len(during) >= 5 * 1.5
    assert max(b - a for a, b in zip(during, during[1:], strict=False)) < 0.5  # steady, not in one burst
    (line,) = [line for line in agent_log if line.startswith("microphone: speech")]
    assert line.startswith("microphone: speech heard, highest level 0.") and "weather" not in line


class BriefSynthesizer(StandInSynthesizer):
    """Speaks any reply in a hundredth of a second."""

    def synthesize(self, text: str) -> Iterator[bytes]:
        yield silence(0.01)


@pytest.mark.parametrize(
    ("synthesizer", "shown"),
    [(StandInSynthesizer(), []), (BriefSynthesizer(), [NO_SOUND])],
    ids=["the start still playing", "the start over"],
)
def test_the_running_agent_tells_the_page_only_when_no_reply_plays(  # AC 2, 8
    tmp_path: Path, synthesizer: StandInSynthesizer, shown: list[str]
) -> None:
    for port in run_agent(Loader(lambda: (StandInTranscriber(), synthesizer)), tmp_path / "turns.jsonl"):
        with page(port) as ws:
            listening = Listening(ws)
            listening.wait_for("reply")
            time.sleep(0.1)
            listening.say(silence(6))  # sent faster than it would be spoken, so the long start still plays
            listening.wait_for("level", count=60, timeout=10)
            time.sleep(0.1)
    assert told([m for _, m in listening.messages]) == shown


def warned(messages: list[dict[str, Any]]) -> list[str]:
    return [m["text"] for m in messages if m["type"] == "own_voice"]


def test_the_page_is_told_once_that_the_assistant_hears_itself(agent_log: list[str]) -> None:  # Step 010, AC 12, 15
    assert warned(sent([(HEARD, 1.0), (ROOM, 9.0)], playing=lambda: True, earphones=True)) == [OWN_VOICE]
    assert [line for line in agent_log if line.startswith(("session", "first reply"))] == [
        "session: echo cancellation off",
        "first reply: 66% taken for speech, warning at 50%",
    ]


def test_a_quiet_first_reply_gives_no_warning(agent_log: list[str]) -> None:  # Step 010, AC 12, 15
    assert warned(sent([(ROOM, 2.0), (HEARD, 5.0)], playing=lambda: True, earphones=True)) == []
    assert "first reply: 0% taken for speech, warning at 50%" in agent_log


def test_with_the_box_unticked_nothing_is_judged(agent_log: list[str]) -> None:  # Step 010, AC 12, 15
    assert warned(sent([(HEARD, 3.0)], playing=lambda: True, earphones=False)) == []
    assert [line for line in agent_log if line.startswith(("session", "first reply"))] == [
        "session: echo cancellation on"
    ]


def test_nothing_is_judged_before_the_page_plays_the_reply(agent_log: list[str]) -> None:  # Step 010, AC 12
    assert warned(sent([(HEARD, 3.0)], playing=lambda: True)) == []
    assert not [line for line in agent_log if line.startswith(("session", "first reply"))]


def test_a_first_reply_cut_short_is_logged_as_not_judged(agent_log: list[str]) -> None:  # Step 010, AC 15
    assert warned(sent([(HEARD, 1.0)], playing=lambda: False, earphones=True)) == []
    assert "first reply: too short to judge" in agent_log


@pytest.mark.parametrize(
    ("fields", "line"),
    [
        ({"earphones": True, "echo_cancellation": False}, ["session: echo cancellation off"]),
        ({"earphones": False, "echo_cancellation": True}, ["session: echo cancellation on"]),
        ({"earphones": "yes"}, []),  # not what the page sends: refused, and the session goes on
    ],
)
def test_the_running_agent_logs_what_the_page_says_of_the_session(  # Step 010, AC 15
    tmp_path: Path, agent_log: list[str], fields: dict[str, Any], line: list[str]
) -> None:
    for port in run_agent(Loader(lambda: (StandInTranscriber(), StandInSynthesizer())), tmp_path / "turns.jsonl"):
        with page(port) as ws:
            listening = Listening(ws)
            listening.wait_for("reply")
            ws.send(json.dumps({"type": "reply_heard", **fields}))
            ws.send(json.dumps({"type": "ping", "t": 1}))
            listening.wait_for("pong", timeout=10)
    assert [entry for entry in agent_log if entry.startswith("session")] == line
