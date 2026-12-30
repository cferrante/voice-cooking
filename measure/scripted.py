"""The scripted run: a fixed conversation on the built-in recipe, with the right answer known for
each line, so that two versions of the assistant can be compared (docs/results.md).

It is typed, through text mode, or spoken, through the voice agent's conversation: a voice says each
line and the speech model hears it. The page, the microphone and the network take no part.
"""

import io
import json
import re
import tempfile
import time
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Literal

from cooking.__main__ import main as text_mode
from cooking.recipe import SCRAMBLED_EGGS
from cooking.turnlog import Turn
from measure.from_recipe import from_recipe
from measure.speech import spoken
from voice.conversation import Conversation
from voice.interfaces import Synthesizer, Transcriber
from voice.utterance import SILENCE_S

RECIPE = SCRAMBLED_EGGS
_NS = 1_000_000_000
_LEADS = {"next": 1, "back": -1, "same": 0}


@dataclass(frozen=True)
class Ask:
    said: str
    about: Literal["step", "quantity", "other"]  # what it counts towards; any reply can be made up
    # A step: where it leads, "next", "back" or "same". A quantity: the recipe's line. Any other: a
    # pattern for the reply, which is in no count, but is shown as a miss when it is wrong.
    right: str = ""


@dataclass(frozen=True)
class Wait:
    seconds: int
    rings: int | None = None  # the step whose timer ends at that second; None: none may end


SCRIPT: tuple[Ask | Wait, ...] = (
    Ask("How many eggs do I need?", "quantity", "4 large eggs"),
    Ask("How much milk?", "quantity", "3 tablespoons whole milk"),
    Ask("Repeat that.", "step", "same"),
    Ask("Next step.", "step", "next"),
    Ask("How much butter?", "quantity", "2 tablespoons butter"),
    Ask("Next.", "step", "next"),
    Ask("Start the timer.", "other"),  # step 3: 20 seconds
    Wait(15),
    Ask("How much salt do I use?", "quantity", "1/4 teaspoon salt"),
    Wait(4),
    Wait(1, rings=3),
    Ask("How much black pepper?", "quantity", "a pinch of black pepper"),
    Ask("Go back.", "step", "back"),
    Ask("Next.", "step", "next"),
    Ask("Next.", "step", "next"),
    Ask("Again.", "step", "same"),
    Ask("Next.", "step", "next"),
    Ask("Set a timer.", "other"),  # step 5: 2 to 3 minutes, so 2
    Ask("How much flour?", "other"),  # not in the recipe
    Wait(60),
    Ask("Previous.", "step", "back"),
    Wait(59),
    Wait(1, rings=5),
    Ask("Next.", "step", "next"),
    Ask("Next step.", "step", "next"),
    Ask("How many chives do I add?", "quantity", "1 tablespoon chopped chives"),
    Ask("Next.", "step", "next"),  # already at the last step
    Ask("How hot should the pan be?", "other"),  # the recipe doesn't say
    Ask("How much butter do I put in?", "quantity", "2 tablespoons butter"),
    # Two timers at once, one of them stopped, and the questions about them (step 009).
    Ask("What step am I on?", "other", r"Step 6 of 6\."),
    Ask("Go back.", "step", "back"),
    Ask("Start the timer.", "other", r"Timer started for step 5: .+"),  # 2 minutes
    Ask("Back.", "step", "back"),
    Ask("Previous.", "step", "back"),
    Wait(10),
    Ask("Start the timer.", "other", r"Timer started for step 3: .+"),  # 20 seconds
    Wait(5),
    # The spoken run takes a moment to hear the question, so a second or two may be gone.
    Ask(
        "How long is left?",
        "other",
        r"The step 3 timer has 1[2-5] seconds left\. The step 5 timer has about 2 minutes left\.",
    ),
    Wait(14),
    Wait(1, rings=3),
    Ask("Stop the timer.", "other", r"The step 3 timer is already done\. The step 5 timer is still running\."),
    Ask("Set a timer.", "other", r"Timer started for step 3: .+"),
    Ask("Stop the step three timer.", "other", r"The step 3 timer is stopped\."),
    Wait(89),  # past the end of the one that was stopped
    Wait(1, rings=5),
    Ask("Check the timers.", "other", r"No timer is running\."),
)


@dataclass(frozen=True)
class Counts:
    step: int = 0
    steps: int = 0
    quantity: int = 0
    quantities: int = 0
    timer: int = 0
    timers: int = 0
    made_up: int = 0
    longest_wait_us: int | None = None  # spoken only: from the end of speech to the reply's first sound


@dataclass(frozen=True)
class Result:
    counts: Counts
    misses: list[str] = field(default_factory=list)  # what went wrong, one line for each


Line = dict[str, Any]  # a line of the turn log
Answered = list[tuple[Ask | Wait, list[Line]]]  # each entry of the script, with the lines it led to


def _is_right(entry: Ask | Wait, lines: list[Line]) -> bool:
    if isinstance(entry, Wait):
        if entry.rings is None:
            return not lines
        done = f"The step {entry.rings} timer is done."
        return len(lines) == 1 and lines[0]["source"] == "timer" and lines[0]["reply"].startswith(done)
    cooks = [line for line in lines if line["source"] != "timer"]
    if not cooks:  # nothing was heard
        return False
    turn = cooks[-1]
    if entry.about == "other":
        return re.fullmatch(entry.right, turn["reply"]) is not None
    if entry.about == "quantity":
        return bool(turn["reply"] == f"The ingredient list says: {entry.right}.")
    total = len(RECIPE.steps)
    step = min(max(turn["step_before"] + _LEADS[entry.right], 1), total)
    told = f"Step {step} of {total}: {RECIPE.steps[step - 1]}"
    return bool(turn["step_after"] == step and turn["reply"].endswith(told))


def _count(answered: Answered) -> Result:
    right = {"step": 0, "quantity": 0, "timer": 0}
    asked = dict(right)
    misses, waits, made_up = [], [], 0
    for entry, lines in answered:
        about = "timer" if isinstance(entry, Wait) else entry.about
        if isinstance(entry, Ask):
            expected, counted = repr(entry.said), about != "other"
            checked = counted or bool(entry.right)
        else:
            expected = "no timer to end" if entry.rings is None else f"the step {entry.rings} timer to end"
            checked, counted = True, entry.rings is not None
        got = "; ".join(f"heard {line['input']!r}, told {line['reply']!r}" for line in lines) or "nothing"
        is_right = not checked or _is_right(entry, lines)
        if counted:
            asked[about] += 1
            right[about] += is_right
        if not is_right:
            misses.append(f"{about}: {expected}: {got}")
        for line in lines:
            if not from_recipe(line["reply"], RECIPE):
                made_up += 1
                misses.append(f"made up: {expected}: {got}")
            if line["reply"] and "reply_start_us" in line:
                waits.append(line["reply_start_us"])
    counts = Counts(
        step=right["step"],
        steps=asked["step"],
        quantity=right["quantity"],
        quantities=asked["quantity"],
        timer=right["timer"],
        timers=asked["timer"],
        made_up=made_up,
        longest_wait_us=max(waits, default=None),
    )
    return Result(counts, misses)


def typed_run() -> Result:
    """Through text mode itself, on a clock that only the script's waits move."""
    answered: Answered = []
    now = 0

    with tempfile.TemporaryDirectory(prefix="scripted-") as folder:
        log = Path(folder) / "turns.jsonl"

        def typing() -> Iterator[str]:
            nonlocal now
            read = 0
            for entry in SCRIPT:
                if isinstance(entry, Wait):
                    now += entry.seconds * _NS
                    answered.append((entry, []))
                    continue
                yield entry.said + "\n"
                lines = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()][read:]
                read += len(lines)
                # Text mode tells a timer's end when the next line is typed, so it belongs to the wait.
                if answered and isinstance(answered[-1][0], Wait):
                    answered[-1][1].extend(line for line in lines if line["source"] == "timer")
                    lines = [line for line in lines if line["source"] != "timer"]
                answered.append((entry, lines))

        code = text_mode(["--log", str(log)], typing(), io.StringIO(), io.StringIO(), {}, clock_ns=lambda: now)
    if code != 0:
        raise RuntimeError(f"text mode ended with status {code}")
    return _count(answered)


class _Clock:
    """Runs only while a line is being answered: the wait is measured as it is, and a slow computer
    can't bring a timer's end forward."""

    def __init__(self) -> None:
        self.at = 0
        self.began: int | None = None

    def __call__(self) -> int:
        return self.at + (0 if self.began is None else time.perf_counter_ns() - self.began)


def spoken_run(cook: Synthesizer, voice: Synthesizer, ear: Transcriber, rest_s: float = 0) -> Result:
    """Through the agent's conversation: `cook` says each line, `ear` hears it and `voice` answers.
    For a fair wait, no speech is being made as a line is heard: the lines are made first, and the
    computer rests `rest_s` before each, as it would while a reply plays."""
    lines = {entry.said: spoken(entry.said, cook) for entry in SCRIPT if isinstance(entry, Ask)}
    turns: list[Turn] = []
    clock = _Clock()
    answered: Answered = []
    talk = Conversation(ear, voice, turns.append, clock_ns=clock, recipe=RECIPE)
    list(talk.greeting())
    for entry in SCRIPT:
        turns.clear()
        if isinstance(entry, Wait):
            clock.at += entry.seconds * _NS
            while list(talk.timer_end()):
                pass
        else:
            time.sleep(rest_s)
            talk.speech_started()
            talk.audio(lines[entry.said])
            clock.began = time.perf_counter_ns()
            # Speech counts as ended only after a pause, which the cook waits through too.
            earlier = list(talk.session.timers)
            list(talk.speech_stopped(clock() - int(SILENCE_S * _NS)))
            clock.began = None
            # The script's waits count from when a timer starts, so the time taken to hear is left out.
            talk.session.timers = [
                timer if timer in earlier else replace(timer, ends_ns=clock.at + timer.seconds * _NS)
                for timer in talk.session.timers
            ]
        answered.append((entry, [json.loads(turn.line()) for turn in turns]))
    return _count(answered)
