"""The timer in text mode, on a fake clock: AC 12 of step 003 (decision 025). Text mode waits on
the cook's typing, so a timer that has ended is printed, and logged, before the next input's reply."""

import errno
import io
import json
import os
from pathlib import Path

import pytest

import cooking.__main__
from cooking.__main__ import main

S = 1_000_000_000
STEP_3 = "Step 3 of 6: Pour in the eggs and leave them for 20 seconds, until the edges begin to set."
STEP_4 = "Step 4 of 6: Push the eggs slowly from the edge to the centre with a spatula, making large soft curds."
DONE = "The step 3 timer is done."


class FakeClock:
    """A monotonic clock that reads the time each input arrives at, one reading per input."""

    def __init__(self, *times_ns: int) -> None:
        self.times = list(times_ns)

    def __call__(self) -> int:
        assert self.times, "the clock was read more often than there were inputs"
        return self.times.pop(0)


def run(tmp_path: Path, said: str, clock: FakeClock) -> tuple[list[str], list[dict[str, object]]]:
    log, out = tmp_path / "turns.jsonl", io.StringIO()
    assert main(["--log", str(log)], io.StringIO(said), out, io.StringIO(), {}, clock_ns=clock) == 0
    assert clock.times == [], "an input didn't read the clock"
    lines = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    return out.getvalue().splitlines()[1:], lines  # without the opening line


def test_an_input_after_the_end_prints_it_first(tmp_path: Path) -> None:  # AC 12
    out, _ = run(tmp_path, "next\nnext\nstart the timer\nnext\n", FakeClock(0, 0, 7 * S, 27 * S))
    assert out == [
        "Step 2 of 6: Melt the butter in a nonstick pan over medium-low heat until it foams.",
        STEP_3,
        "Timer started for step 3: 20 seconds.",
        DONE,
        STEP_4,
    ]


def test_an_input_before_the_end_prints_nothing_for_it(tmp_path: Path) -> None:  # AC 12
    out, log = run(tmp_path, "next\nnext\nstart the timer\nnext\n", FakeClock(0, 0, 7 * S, 27 * S - 1))
    assert DONE not in out
    assert out[-1] == STEP_4
    assert [line["source"] for line in log] == ["text"] * 4


def test_the_end_is_logged_before_the_input_that_found_it(tmp_path: Path) -> None:  # AC 9, 12
    said = "next\nnext\nstart the timer\nnext\nrepeat\n"
    _, log = run(tmp_path, said, FakeClock(0, 0, 7 * S, 10 * S, 27 * S))
    assert [(line["source"], line["action"]) for line in log] == [
        ("text", "next"),
        ("text", "next"),
        ("text", "timer_start"),
        ("text", "next"),
        ("timer", "timer_done"),
        ("text", "repeat"),
    ]
    end = log[4]
    assert (end["input"], end["reply"], end["timer_step"]) == ("", DONE, 3)
    assert end["step_before"] == end["step_after"] == 4  # the cook had moved on to step 4


def test_the_end_is_printed_once(tmp_path: Path) -> None:  # AC 12
    out, log = run(tmp_path, "next\nnext\nstart the timer\nnext\nrepeat\n", FakeClock(0, 0, 0, 20 * S, 60 * S))
    assert out.count(DONE) == 1
    assert sum(line["source"] == "timer" for line in log) == 1


def test_a_timer_started_after_one_ended_runs_from_its_own_start(tmp_path: Path) -> None:  # AC 4, 12
    said = "next\nnext\nstart the timer\nstart the timer\nrepeat\n"
    out, _ = run(tmp_path, said, FakeClock(0, 0, 0, 30 * S, 49 * S))
    assert out[-3:] == [DONE, "Timer started for step 3: 20 seconds.", STEP_3]  # the second runs to 50 s


def test_two_ends_are_told_before_the_reply_to_the_next_line(tmp_path: Path) -> None:  # Step 009, AC 18
    said = "next\nnext\nnext\nnext\nstart the timer\nback\nback\nstart the timer\nrepeat\n"
    out, log = run(tmp_path, said, FakeClock(0, 0, 0, 0, 0, S, S, S, 300 * S))
    done = [DONE, "The step 5 timer is done. The recipe says 2 to 3 minutes."]  # step 5's was started first
    assert out[-3:] == [*done, STEP_3]
    assert [(line["action"], line.get("timer_step")) for line in log[-3:]] == [
        ("timer_done", 3),
        ("timer_done", 5),
        ("repeat", None),
    ]
    assert [line["reply"] for line in log[-3:]] == [*done, STEP_3]


class FailingLog(io.StringIO):
    """A turn log whose writes fail from the `fail_at`-th on, as on a disk that fills up."""

    def __init__(self, fail_at: int) -> None:
        super().__init__()
        self.writes, self.fail_at = 0, fail_at

    def write(self, text: str) -> int:
        self.writes += 1
        if self.writes >= self.fail_at:
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        return super().write(text)


def test_a_failed_write_of_the_timer_line_stops_the_session(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 9
    # Three cook's turns are written, then the timer line fails: the session stops, unlogged
    # turns never follow, and the next input gets no reply.
    monkeypatch.setattr(cooking.__main__, "open", lambda *_args, **_kwargs: FailingLog(fail_at=4), raising=False)
    out, err = io.StringIO(), io.StringIO()
    said = io.StringIO("next\nnext\nstart the timer\nnext\n")
    assert main(["--log", "turns.jsonl"], said, out, err, {}, clock_ns=FakeClock(0, 0, 7 * S, 27 * S)) == 2
    assert err.getvalue() == "cooking: can't write the turn log turns.jsonl: No space left on device\n"
    assert out.getvalue().splitlines()[-1] == DONE  # told, then stopped: step 4 never printed
