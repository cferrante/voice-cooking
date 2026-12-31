"""The agent over its WebSocket, run in this process on a spare port. With the stand-in
speech it loads no model; the end-to-end turn with Whisper and Piper is marked `model` and runs
in make verify only (decision 015)."""

import itertools
import json
import socket
import threading
import time
from array import array
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from websockets.exceptions import ConnectionClosed
from websockets.sync.client import ClientConnection, connect

from cooking.recipe import SCRAMBLED_EGGS, Recipe
from cooking.session import Session
from measure.speech import spoken
from tests.standins import StandInSynthesizer, StandInTranscriber
from tests.test_questions import BACKGROUND
from voice import web
from voice.interfaces import Synthesizer, Transcriber
from voice.models import ModelMissing
from voice.wire import SAMPLE_RATE


def spare_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class Loader:
    """Speech parts for the agent, counting how often it asks for them."""

    def __init__(self, make: Any) -> None:
        self.make, self.calls = make, 0

    def __call__(self) -> tuple[Transcriber, Synthesizer]:
        self.calls += 1
        return self.make()  # type: ignore[no-any-return]


def run_agent(loader: Loader, log: Path, recipe: Recipe = SCRAMBLED_EGGS) -> Iterator[int]:
    port = spare_port()
    agent = web.Agent(port, speech=loader, turn_log=log, recipe=recipe)
    thread = threading.Thread(target=agent.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not agent.started and time.monotonic() < deadline:
        time.sleep(0.05)
    assert agent.started, "the agent didn't start"
    yield port
    agent.stop()
    thread.join(timeout=10)


@pytest.fixture(scope="module")
def stand_in_loader() -> Loader:
    return Loader(lambda: (StandInTranscriber("next"), StandInSynthesizer()))


@pytest.fixture(scope="module")
def agent(stand_in_loader: Loader, tmp_path_factory: pytest.TempPathFactory) -> Iterator[int]:
    yield from run_agent(stand_in_loader, tmp_path_factory.mktemp("log") / "turns.jsonl")


def page(port: int) -> ClientConnection:
    return connect(f"ws://127.0.0.1:{port}/ws", origin=f"http://localhost:{port}", open_timeout=10)


def until(ws: ClientConnection, kind: str, timeout: float = 30) -> tuple[dict[str, Any], int]:
    """Read until a control message of `kind`; also the audio bytes received before it."""
    audio, deadline = 0, time.monotonic() + timeout
    while time.monotonic() < deadline:
        message = ws.recv(timeout=deadline - time.monotonic())
        if isinstance(message, bytes):
            audio += len(message)
        elif (body := json.loads(message))["type"] == kind:
            return body, audio
    raise AssertionError(f"no {kind!r} message")


def audio_for(ws: ClientConnection, seconds: float) -> int:
    """The audio bytes received over the next `seconds`."""
    received, deadline = 0, time.monotonic() + seconds
    while (left := deadline - time.monotonic()) > 0:
        try:
            message = ws.recv(timeout=left)
        except TimeoutError:
            break
        if isinstance(message, bytes):
            received += len(message)
    return received


def test_connecting_speaks_the_recipe_start(agent: int) -> None:  # AC 3
    with page(agent) as ws:
        reply, _ = until(ws, "reply")
        assert reply["text"] == Session(SCRAMBLED_EGGS).start().text
        assert audio_for(ws, 1.0) > 0  # the start, spoken


def test_a_ping_is_answered(agent: int) -> None:  # AC 1
    with page(agent) as ws:
        ws.send('{"type": "ping", "t": 42}')
        assert until(ws, "pong")[0] == {"type": "pong", "t": 42}


def test_own_page_origin_connects(agent: int) -> None:  # AC 10
    for origin in (f"http://localhost:{agent}", f"http://127.0.0.1:{agent}"):
        with connect(f"ws://127.0.0.1:{agent}/ws", origin=origin, open_timeout=10) as ws:  # type: ignore[arg-type]
            until(ws, "reply")


def failing(error: Exception) -> Loader:
    def make() -> tuple[Transcriber, Synthesizer]:
        raise error

    return Loader(make)


@pytest.mark.parametrize(
    ("error", "shown"),
    [
        (ModelMissing("http:whisper-base-en-model isn't installed: run make setup"), "run make setup"),
        (OSError("a damaged model file"), "the agent's log"),
    ],
)
def test_a_model_that_fails_to_load_is_shown_on_the_page(  # AC 15
    tmp_path: Path, error: Exception, shown: str
) -> None:
    for port in run_agent(failing(error), tmp_path / "turns.jsonl"):
        with page(port) as ws:
            message, _ = until(ws, "error")
            assert shown in message["text"]
            with pytest.raises(ConnectionClosed):
                ws.recv(timeout=5)
            assert ws.close_code == 1011  # the server's error


def test_the_speech_parts_are_loaded_once(agent: int, stand_in_loader: Loader) -> None:  # AC 7
    for _ in range(2):
        with page(agent) as ws:
            until(ws, "reply")
    assert stand_in_loader.calls == 1


@pytest.mark.model
def test_a_spoken_next_is_answered_spoken_and_logged(tmp_path: Path) -> None:  # AC 2, AC 3, AC 5
    from voice.stt_whisper import WhisperTranscriber
    from voice.tts_piper import PiperSynthesizer

    piper = PiperSynthesizer.installed(steady=True)  # what the test says, the same every run
    loader = Loader(lambda: (WhisperTranscriber.installed(), PiperSynthesizer.installed()))
    log = tmp_path / "turns.jsonl"
    for port in run_agent(loader, log):
        with page(port) as ws:
            until(ws, "reply")  # the start
            speech = spoken("next", piper) + b"\x00\x00" * SAMPLE_RATE  # then a second's silence
            chunk = SAMPLE_RATE // 50 * 2  # 20 ms, as the page sends
            for i in range(0, len(speech), chunk):
                ws.send(speech[i : i + chunk])
                time.sleep(0.005)
            heard, _ = until(ws, "heard", timeout=60)
            reply, _ = until(ws, "reply")
            assert heard["text"].lower().startswith("next")
            session = Session(SCRAMBLED_EGGS)
            session.start()
            assert reply["text"] == session.next().text
            assert audio_for(ws, 2.0) > 0
    (line,) = [json.loads(x) for x in log.read_text().splitlines()]
    assert (line["source"], line["action"], line["step_after"]) == ("voice", "next", 2)
    assert line["stt_us"] > 0 and line["reply_start_us"] >= line["stt_us"]


class Listening:
    """The page's side of a connection, read on a thread: each control message and the reply
    audio, with when it arrived, so a test can send speech while a reply plays."""

    def __init__(self, ws: ClientConnection) -> None:
        self.ws, self.messages, self.audio = ws, [], []  # type: ignore[var-annotated]
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()

    def _read(self) -> None:
        try:
            for message in self.ws:
                if isinstance(message, bytes):
                    self.audio.append((time.monotonic(), len(message)))
                else:
                    self.messages.append((time.monotonic(), json.loads(message)))
        except Exception:  # the connection closed
            return

    def kinds(self) -> list[str]:
        return [m["type"] for _, m in self.messages]

    def wait_for(self, kind: str, count: int = 1, timeout: float = 60) -> dict[str, Any]:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            found = [m for _, m in self.messages if m["type"] == kind]
            if len(found) >= count:
                return found[count - 1]
            time.sleep(0.05)
        raise AssertionError(f"no {kind!r} message #{count}; got {self.kinds()}")

    def was_playing_at_last_stop(self) -> bool:
        """Whether a reply was playing until then: a command said in silence brings a stop too."""
        stop = [at for at, m in self.messages if m["type"] == "stop"][-1]
        return any(stop - 0.5 < at < stop for at, _ in self.audio)

    def say(self, pcm: bytes) -> None:
        chunk = SAMPLE_RATE // 50 * 2  # 20 ms, as the page sends
        for i in range(0, len(pcm), chunk):
            self.ws.send(pcm[i : i + chunk])
            time.sleep(0.005)

    def say_at_pace(self, pcm: bytes) -> None:
        """Sends `pcm` as fast as a microphone would, so what comes back can be timed."""
        chunk, start = SAMPLE_RATE // 50 * 2, time.monotonic()
        for i in range(0, len(pcm), chunk):
            self.ws.send(pcm[i : i + chunk])
            time.sleep(max(0.0, start + (i + chunk) / 2 / SAMPLE_RATE - time.monotonic()))


@pytest.fixture(scope="module")
def models(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[int, Synthesizer, Path]]:
    """One agent with Whisper and Piper for the spoken tests, and Piper to speak to it."""
    from voice.stt_whisper import WhisperTranscriber
    from voice.tts_piper import PiperSynthesizer

    piper = PiperSynthesizer.installed(steady=True)  # what the test says, the same every run
    log = tmp_path_factory.mktemp("spoken") / "turns.jsonl"
    for port in run_agent(Loader(lambda: (WhisperTranscriber.installed(), PiperSynthesizer.installed())), log):
        yield port, piper, log


def lines(log: Path) -> list[dict[str, Any]]:
    return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []


@pytest.mark.model
def test_a_command_said_over_a_reply_stops_it(models: tuple[int, Synthesizer, Path]) -> None:  # AC 6
    port, piper, log = models
    with page(port) as ws:
        heard = Listening(ws)
        heard.wait_for("reply")  # the recipe's start, several seconds long, now playing
        time.sleep(1.0)
        heard.say(spoken("next", piper) + b"\x00\x00" * SAMPLE_RATE)
        heard.wait_for("stop", timeout=30)
        reply = heard.wait_for("reply", count=2)
        assert reply["step"] == 2
        stopped = next(t for t, m in heard.messages if m["type"] == "stop")
        answered = next(t for t, m in heard.messages if m["type"] == "reply" and m["step"] == 2)
        assert stopped <= answered  # the start was cut short before step 2 was spoken


def at_half_loudness(pcm: bytes) -> bytes:
    """At full loudness nearly every word is heard at any setting, so nothing would be tested."""
    return array("h", (x // 2 for x in array("h", pcm))).tobytes()


@pytest.mark.model
@pytest.mark.parametrize("word", ["next", "back", "repeat"])
def test_a_short_word_over_a_reply_stops_it_the_first_time(  # step 010, AC 3
    word: str, models: tuple[int, Synthesizer, Path]
) -> None:
    from voice.tts_piper import PiperSynthesizer

    piper = PiperSynthesizer.installed()  # said a little differently each time, as a person would
    stopped = 0
    with page(models[0]) as ws:
        heard = Listening(ws)
        heard.wait_for("reply")
        for _ in range(20):
            replies = heard.kinds().count("reply")
            heard.say(at_half_loudness(spoken(word, piper)) + b"\x00\x00" * SAMPLE_RATE)
            try:  # a busy computer answers late, and only a word that isn't heard should count as missed
                heard.wait_for("reply", count=replies + 1, timeout=15)
            except AssertionError:
                continue  # not heard, or heard wrong
            stopped += heard.was_playing_at_last_stop()
    assert stopped >= 18


@pytest.mark.model
def test_no_background_sentence_stops_a_reply(models: tuple[int, Synthesizer, Path]) -> None:  # step 010, AC 4
    port, piper, _ = models
    answered = 0
    for said in BACKGROUND:
        with page(port) as ws:
            heard = Listening(ws)
            heard.wait_for("reply")  # the recipe's start, several seconds long, now playing
            heard.say(at_half_loudness(spoken(said, piper)) + b"\x00\x00" * SAMPLE_RATE)
            answered += heard.wait_for("heard", timeout=30)["kind"] != "other"
            time.sleep(0.2)
            assert "stop" not in heard.kinds(), said
    assert answered <= 5


@pytest.mark.model
def test_background_speech_neither_stops_a_reply_nor_gets_one(
    models: tuple[int, Synthesizer, Path],
) -> None:  # AC 6, AC 14
    port, piper, log = models
    with page(port) as ws:
        heard = Listening(ws)
        heard.wait_for("reply")
        time.sleep(1.0)
        heard.say(spoken("We have several reports on the incident.", piper) + b"\x00\x00" * SAMPLE_RATE)
        said = heard.wait_for("heard", timeout=30)
        time.sleep(1.0)
        assert said["kind"] == "other"
        assert "stop" not in heard.kinds() and heard.kinds().count("reply") == 1
    # Found by what was heard: an earlier test's turn can be logged after this one starts.
    (line,) = [x for x in lines(log) if x["input"] == said["text"]]
    assert (line["action"], line["reply"], line["source"]) == ("unknown", "", "voice")


@pytest.mark.model
def test_a_question_said_over_a_reply_is_answered_after_it(
    models: tuple[int, Synthesizer, Path],
) -> None:  # Step 005, AC 6
    port, piper, _ = models
    with page(port) as ws:
        heard = Listening(ws)
        heard.wait_for("reply")  # the recipe's start, several seconds long, now playing
        time.sleep(1.0)
        heard.say(spoken("How long do I cook it for?", piper) + b"\x00\x00" * SAMPLE_RATE)
        assert heard.wait_for("heard", timeout=30)["kind"] == "question"
        assert heard.wait_for("reply", count=2, timeout=30)["text"] == "I didn't understand that question."
        time.sleep(1.0)  # for its audio to arrive
        asked = next(t for t, m in heard.messages if m["type"] == "heard")
        answered = [t for t, m in heard.messages if m["type"] == "reply"][1]
        start = [t for t, _ in heard.audio if t < answered]
        assert "stop" not in heard.kinds()
        assert start[-1] > asked, "the start had already ended, so nothing was waited for"
        assert max(b - a for a, b in itertools.pairwise(start)) < 0.5, "the start's audio was broken up"
        assert heard.audio[-1][0] > answered


@pytest.mark.model
def test_a_command_inside_background_speech_is_answered(models: tuple[int, Synthesizer, Path]) -> None:  # AC 14
    port, piper, log = models
    with page(port) as ws:
        heard = Listening(ws)
        heard.wait_for("reply")
        heard.say(spoken("Good night. Next.", piper) + b"\x00\x00" * SAMPLE_RATE)
        assert heard.wait_for("reply", count=2)["step"] == 2


# A recipe whose first step times 6 seconds, and whose second takes far longer than that to say,
# so the timer ends while step 2 is being spoken (step 003, AC 6, 7 and 10).
TIMED = Recipe(
    title="Timer check",
    ingredients=(),
    steps=(
        "Leave it for 6 seconds.",
        "Stir it slowly from the edge to the centre, then all the way round the pan, then once more "
        "from the edge to the centre, keeping the heat low and the spoon moving, and taste it twice "
        "before you take the pan off the heat and set it down on a board to rest.",
    ),
)
TIMED_DONE = "The step 1 timer is done."


@pytest.fixture(scope="module")
def timed(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[int, Synthesizer, Path]]:
    """One agent on the timed recipe, with Whisper and Piper."""
    from voice.stt_whisper import WhisperTranscriber
    from voice.tts_piper import PiperSynthesizer

    piper = PiperSynthesizer.installed(steady=True)  # what the test says, the same every run
    log = tmp_path_factory.mktemp("timed") / "turns.jsonl"
    for port in run_agent(
        Loader(lambda: (WhisperTranscriber.installed(), PiperSynthesizer.installed())), log, recipe=TIMED
    ):
        yield port, piper, log


def timer_lines(log: Path, timeout: float = 10) -> list[dict[str, Any]]:
    """The log's timer lines, once there is one: it is written when the announcement has been made
    or is cut short, which can be a moment after its text reaches the page."""
    deadline = time.monotonic() + timeout
    while not (found := [x for x in lines(log) if x["source"] == "timer"]) and time.monotonic() < deadline:
        time.sleep(0.1)
    return found


def at(heard: Listening, kind: str, text: str) -> float:
    """When the first message of `kind` whose text starts with `text` arrived."""
    return next(t for t, m in heard.messages if m["type"] == kind and m.get("text", "").startswith(text))


@pytest.mark.model
def test_the_timer_end_is_heard_on_time_and_stops_a_reply(timed: tuple[int, Synthesizer, Path]) -> None:  # AC 6, 7
    port, piper, log = timed
    with page(port) as ws:
        heard = Listening(ws)
        heard.wait_for("reply")
        heard.say(spoken("start the timer", piper) + b"\x00\x00" * SAMPLE_RATE)
        heard.wait_for("reply", count=2)
        heard.say(spoken("next", piper) + b"\x00\x00" * SAMPLE_RATE)
        heard.wait_for("reply", count=3)  # step 2, long to say, playing when the timer ends
        heard.wait_for("reply", count=4, timeout=30)
        started = at(heard, "reply", "Timer started for step 1: 6 seconds.")
        step_2 = at(heard, "reply", "Step 2 of 2")
        ended = at(heard, "reply", TIMED_DONE)
        assert 6.0 - 0.5 <= ended - started <= 6.0 + 1.0  # within 1 s of its end
        assert any(step_2 < t <= ended for t, m in heard.messages if m["type"] == "stop")  # step 2 cut short
        (line,) = timer_lines(log)  # the page still open: the announcement runs to its end
    assert (line["action"], line["reply"], line["timer_step"], line["step_before"]) == ("timer_done", TIMED_DONE, 1, 2)


@pytest.mark.model
def test_a_closed_page_leaves_its_timer_unspoken(timed: tuple[int, Synthesizer, Path]) -> None:  # AC 10
    port, piper, log = timed
    before = len(lines(log))
    with page(port) as ws:
        heard = Listening(ws)
        heard.wait_for("reply")
        heard.say(spoken("start the timer", piper) + b"\x00\x00" * SAMPLE_RATE)
        heard.wait_for("reply", count=2)
    time.sleep(8.0)  # past the timer's end
    after = lines(log)[before:]
    assert [x["action"] for x in after] == ["timer_start"], "a closed page's timer was spoken or logged"
