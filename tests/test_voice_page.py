"""What the page is sent: the recipe's name, the current step, every timer and the ingredients, on the
start, every reply, and a timer's start, stop and end. AC 8 of step 003, and AC 13, 15 and 28 of
step 009. Pure: stand-in speech, a clock the test sets; how the page looks is a manual check."""

import asyncio
import json
import re
from pathlib import Path
from typing import Any

import pytest

from cooking.recipe import SCRAMBLED_EGGS, Ingredient, Recipe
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


TIMER_3 = {"name": "step 3 timer", "step": 3, "sentence": SCRAMBLED_EGGS.steps[2]}
TIMER_5 = {"name": "step 5 timer", "step": 5, "sentence": SCRAMBLED_EGGS.steps[4]}


def test_the_start_shows_the_recipe_step_1_and_no_timer() -> None:  # AC 8; step 009, AC 13, AC 28
    talk = Conversation(StandInTranscriber(), StandInSynthesizer(), lambda _turn: None, clock_ns=SetClock())
    list(talk.greeting())
    assert talk.view() == {
        "recipe": "Soft scrambled eggs",
        "step": 1,
        "total": 6,
        "step_text": "Step 1 of 6: " + SCRAMBLED_EGGS.steps[0],
        "timers": [],
        "ingredients": [ingredient.line for ingredient in SCRAMBLED_EGGS.ingredients],
    }


def test_a_running_timer_shows_its_step_and_time_left() -> None:  # AC 8
    talk, clock = talk_on_step_3()
    clock.ns = 7 * S
    say(talk, "start the timer")
    clock.ns = 13 * S + 500 * MS
    view = talk.view()
    assert (view["recipe"], view["step"], view["step_text"]) == ("Soft scrambled eggs", 3, STEP_3)
    assert view["timers"] == [{**TIMER_3, "left_ms": 13_500}]


def test_every_timer_is_shown_the_next_to_end_first_then_the_ended() -> None:  # Step 009, AC 13
    talk, clock = talk_on_step_3()
    say(talk, "next")
    say(talk, "next")
    say(talk, "start the timer")  # step 5's is started first, and ends last
    say(talk, "back")
    say(talk, "back")
    say(talk, "start the timer")
    assert talk.view()["timers"] == [{**TIMER_3, "left_ms": 20_000}, {**TIMER_5, "left_ms": 120_000}]
    clock.ns = 20 * S
    list(talk.timer_end())
    assert talk.view()["timers"] == [{**TIMER_5, "left_ms": 100_000}, {**TIMER_3, "done": True}]


def test_a_stopped_timer_leaves_the_page() -> None:  # Step 009, AC 9, AC 13
    talk, _ = talk_on_step_3()
    say(talk, "start the timer")
    say(talk, "stop the timer")
    assert talk.view()["timers"] == []


def test_an_ended_timer_started_again_and_stopped_leaves_the_page_too() -> None:  # Step 009, AC 9, AC 13
    talk, clock = talk_on_step_3()
    say(talk, "start the timer")
    clock.ns = 20 * S
    list(talk.timer_end())
    say(talk, "start the timer")
    say(talk, "stop the timer")
    assert talk.view()["timers"] == []


def test_a_timer_started_again_before_its_end_was_told_is_shown_once() -> None:  # Step 009, AC 13
    talk, clock = talk_on_step_3()
    say(talk, "start the timer")
    clock.ns = 21 * S  # it ended at 20 s, while the cook was speaking
    say(talk, "start the timer")
    assert talk.view()["timers"] == [{**TIMER_3, "left_ms": 20_000}]


def test_a_timers_sentence_is_the_one_that_gives_its_time() -> None:  # Step 009, AC 13
    step = "Add the 2 onions. Simmer for 1.5 hours, covered! Rest for 5 minutes."
    talk = Conversation(
        StandInTranscriber(), StandInSynthesizer(), lambda _turn: None, SetClock(), recipe=Recipe("Soup", (), (step,))
    )
    say(talk, "start the timer")
    assert [timer["sentence"] for timer in talk.view()["timers"]] == ["Simmer for 1.5 hours, covered!"]


def test_html_in_a_recipe_is_sent_as_it_is_written() -> None:  # Step 009, AC 15
    html = "<script>alert(1)</script> <b>Boil</b> for 5 minutes."
    recipe = Recipe(html, (Ingredient(html),), (html,))
    talk = Conversation(StandInTranscriber(), StandInSynthesizer(), lambda _turn: None, SetClock(), recipe=recipe)
    say(talk, "start the timer")
    view = talk.view()
    assert (view["recipe"], view["step_text"], view["ingredients"]) == (html, f"Step 1 of 1: {html}", [html])
    assert view["timers"][0]["sentence"] == html


PAGE = (Path(__file__).resolve().parent.parent / "voice" / "page" / "index.html").read_text(encoding="utf-8")


def script(name: str) -> str:
    """The body of one of the page's functions, as it is written: no test here runs a browser."""
    found = re.search(rf"\n    (?:async )?function {name}\(.*?\n    }}\n", PAGE, re.DOTALL)
    return found[0] if found else ""


def test_the_box_for_earphones_turns_echo_cancellation_off() -> None:  # Step 010, AC 10
    asked = re.search(r"getUserMedia\(\{\s*audio: \{(.*?)\}", script("start"), re.DOTALL)
    assert asked is not None
    assert 'echoCancellation: !$("earphones").checked' in asked[1]
    assert "noiseSuppression: true" in asked[1] and "autoGainControl: true" in asked[1]


def test_the_box_is_unticked_at_first_and_says_what_it_is_for() -> None:  # Step 010, AC 10
    box = re.search(
        r'<input type="checkbox" id="earphones"([^>]*)>\s*I\'m using earphones</label>(.*?)</div>', PAGE, re.DOTALL
    )
    assert box is not None and "checked" not in box[1]
    assert "first words" in box[2] and "speakers" in box[2]


def test_the_browser_keeps_the_choice() -> None:  # Step 010, AC 11
    assert 'localStorage.setItem("earphones"' in PAGE
    assert '$("earphones").checked = localStorage.getItem("earphones")' in PAGE


def test_the_box_cannot_be_changed_during_a_session() -> None:  # Step 010, AC 11
    assert '$("earphones").disabled = true;' in script("start")
    assert '$("earphones").disabled = false;' in script("stop")


def test_the_page_says_when_the_first_reply_starts_and_how_it_listens() -> None:  # Step 010, AC 12, 15
    told = script("play")
    assert 'type: "reply_heard"' in told and 'earphones: $("earphones").checked' in told
    # What the browser says it did, not what it was asked.
    assert "echo_cancellation: Boolean(stream.getAudioTracks()[0].getSettings().echoCancellation)" in told
    assert "if (!replyHeard)" in told and "replyHeard = false;" in script("start")


def test_the_warning_stays_until_the_box_is_changed_or_the_next_start() -> None:  # Step 010, AC 12
    assert '$("own-voice").textContent = message.text;' in script("control")
    assert '$("own-voice").textContent = "";' in script("start")
    assert "own-voice" not in script("stop")  # it says what to do after Stop
    assert re.search(r'\$\("earphones"\)\.onchange = .*?\$\("own-voice"\)\.textContent = "";', PAGE, re.DOTALL)


def test_a_start_that_fails_is_shown_as_a_warning() -> None:  # Step 010, AC 12
    [handler] = re.findall(r'\$\("start"\)\.onclick = (.*?)\n    \$', PAGE, re.DOTALL)
    # stop() empties the line, so the message is written after it.
    assert re.search(r'stop\(\);\s+\$\("microphone"\)\.textContent = `Couldn\'t start: ', handler)


def test_the_page_writes_only_text() -> None:  # Step 009, AC 15
    # Each of these would read what it is given as HTML, and run a script in it.
    assert "textContent" in PAGE
    reads_html = (
        r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|createContextualFragment|DOMParser|srcdoc|\beval\b"
    )
    assert re.findall(reads_html, PAGE) == []


def test_on_another_step_the_timer_keeps_its_own() -> None:  # AC 8
    talk, clock = talk_on_step_3()
    say(talk, "start the timer")
    say(talk, "next")
    view = talk.view()
    assert (view["step"], view["step_text"]) == (4, STEP_4)
    assert view["timers"] == [{**TIMER_3, "left_ms": 20_000}]


def test_an_ended_timer_shows_done_until_its_step_starts_another() -> None:  # AC 8
    talk, clock = talk_on_step_3()
    say(talk, "start the timer")
    say(talk, "next")
    clock.ns = 20 * S
    list(talk.timer_end())
    assert talk.view()["timers"] == [{**TIMER_3, "done": True}]
    say(talk, "back")
    assert talk.view()["timers"] == [{**TIMER_3, "done": True}]
    clock.ns = 30 * S
    say(talk, "start the timer")
    assert talk.view()["timers"] == [{**TIMER_3, "left_ms": 20_000}]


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
    assert reply["timers"] == [{**TIMER_3, "left_ms": 20_000}]
