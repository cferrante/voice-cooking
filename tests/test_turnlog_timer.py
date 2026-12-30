"""Timer lines in the turn log: AC 9 of step 003 (decision 008)."""

import io
import json
from pathlib import Path

import pytest

from cooking.__main__ import main
from cooking.turnlog import Turn

WHEN = "2026-12-14T15:00:00+00:00"
TIMER_FIELDS = {"time", "recipe", "input", "action", "reply", "step_before", "step_after", "source", "timer_step"}


def test_the_start_is_a_cooks_turn(tmp_path: Path) -> None:  # AC 9
    log = tmp_path / "turns.jsonl"
    assert (
        main(["--log", str(log)], io.StringIO("next\nnext\nstart the timer\n"), io.StringIO(), io.StringIO(), {}) == 0
    )
    start = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
    assert (start["input"], start["action"], start["source"]) == ("start the timer", "timer_start", "text")
    assert start["step_before"] == start["step_after"] == 3
    assert "timer_step" not in start


def test_the_end_is_one_timer_line_holding_its_step() -> None:  # AC 9
    line = Turn.timer_done(time=WHEN, recipe="Soup", reply="The step 3 timer is done.", step=5, timer_step=3).line()
    assert line.endswith("\n") and line.count("\n") == 1
    fields = json.loads(line)
    assert set(fields) == TIMER_FIELDS
    assert fields["source"] == "timer"
    assert fields["input"] == ""  # the cook said nothing
    assert fields["action"] == "timer_done"
    assert fields["reply"] == "The step 3 timer is done."
    assert fields["step_before"] == fields["step_after"] == 5  # where the cook is
    assert fields["timer_step"] == 3  # where the timer came from


@pytest.mark.parametrize(
    ("fields", "reason"),
    [
        ({"source": "timer", "input": "", "match_us": None, "turn_us": None}, "a timer line holds timer_step"),
        (
            {"source": "timer", "input": "next", "match_us": None, "turn_us": None, "timer_step": 3},
            "a timer line has no input",
        ),
        (
            {"source": "timer", "input": "", "match_us": 0, "turn_us": 0, "timer_step": 3},
            "a timer line holds no match_us or turn_us",
        ),
        (
            {"source": "text", "input": "next", "match_us": 1, "turn_us": 2, "timer_step": 3},
            "only a timer line holds timer_step",
        ),
        (
            {"source": "text", "input": "next", "match_us": None, "turn_us": 2},
            "a cook's turn holds match_us and turn_us",
        ),
    ],
)
def test_a_line_of_the_wrong_shape_is_refused(fields: dict[str, object], reason: str) -> None:  # AC 9
    with pytest.raises(ValueError, match=reason):
        Turn(time=WHEN, recipe="Soup", action="timer_done", reply="", step_before=1, step_after=1, **fields)  # type: ignore[arg-type]


def test_a_whole_sessions_timers_in_the_log(tmp_path: Path) -> None:  # Step 009, AC 19
    log = tmp_path / "turns.jsonl"
    said = [
        *("next", "next", "start the timer", "next", "next", "start the timer", "stop the timer"),
        *("how long is left", "stop the step 3 timer", "stop the step 3 timer", "next"),
    ]
    clock = iter([*(0 for _ in said[:-1]), 200 * 1_000_000_000])
    typed = io.StringIO("\n".join(said) + "\n")
    assert main(["--log", str(log)], typed, io.StringIO(), io.StringIO(), {}, clock_ns=lambda: next(clock)) == 0
    lines = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert [line["action"] for line in lines] == [
        *("next", "next", "timer_start", "next", "next", "timer_start", "timer_not_stopped"),
        *("timer_left", "timer_stop", "timer_not_stopped", "timer_done", "next"),
    ]
    assert [line["timer_step"] for line in lines if line["source"] == "timer"] == [5]  # none for the one stopped
