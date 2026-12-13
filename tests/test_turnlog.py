"""The turn log, one JSON line per turn: AC 10-11 of step 001 (decision 008)."""

import io
import json
import re
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from cooking.__main__ import log_path, main

RFC3339 = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?(Z|[+-]\d\d:\d\d)")
FIELDS = {"time", "input", "action", "reply", "step_before", "step_after", "match_us", "turn_us"}


class NoRead:
    """Input that fails the test if the session reads it."""

    def __iter__(self) -> Iterator[str]:
        raise AssertionError("input was read")


def run(argv: list[str], said: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = main(argv, io.StringIO(said), out, err, {})
    return code, out.getvalue(), err.getvalue()


def test_one_json_line_per_turn_with_every_field(tmp_path: Path) -> None:  # AC 10
    log = tmp_path / "turns.jsonl"
    code, _, _ = run(["--log", str(log)], "next\nhow much butter\nsing\n")
    assert code == 0
    turns = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert len(turns) == 3
    for turn in turns:
        assert set(turn) == FIELDS
        assert RFC3339.fullmatch(turn["time"])
        assert datetime.fromisoformat(turn["time"]).tzinfo is not None
        assert isinstance(turn["match_us"], int)
        assert turn["turn_us"] >= turn["match_us"] >= 0
    assert [(t["input"], t["action"], t["step_before"], t["step_after"]) for t in turns] == [
        ("next", "next", 1, 2),
        ("how much butter", "how_much", 2, 2),
        ("sing", "unknown", 2, 2),
    ]
    assert turns[1]["reply"] == "The recipe says: 2 tablespoons butter."


def test_the_log_is_appended_not_replaced(tmp_path: Path) -> None:  # AC 10
    log = tmp_path / "turns.jsonl"
    run(["--log", str(log)], "next\n")
    run(["--log", str(log)], "back\n")
    assert len(log.read_text(encoding="utf-8").splitlines()) == 2


def test_an_unwritable_path_fails_before_reading_input(tmp_path: Path) -> None:  # AC 11
    bad = str(tmp_path / "missing" / "turns.jsonl")
    out, err = io.StringIO(), io.StringIO()
    code = main(["--log", bad], NoRead(), out, err, {})
    assert code != 0
    assert bad in err.getvalue()
    assert out.getvalue() == ""


def test_a_write_failing_mid_session_names_the_path() -> None:  # AC 11
    code, _, err = run(["--log", "/dev/full"], "next\n")
    assert code != 0
    assert "/dev/full" in err


def test_input_that_isnt_utf8_is_still_logged(tmp_path: Path) -> None:  # AC 10, AC 11
    # Standard input decodes a stray byte to a lone surrogate; the log must still take it.
    log = tmp_path / "turns.jsonl"
    code, out, err = run(["--log", str(log)], "caf\udce9\nnext\n")
    assert (code, err) == (0, "")
    turns = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert [t["action"] for t in turns] == ["unknown", "next"]
    assert out.splitlines()[-1].startswith("Step 2 of")


def test_the_path_setting_order() -> None:  # AC 10: the path is a setting (decision 008)
    assert log_path("a.jsonl", {"TURN_LOG": "b.jsonl"}) == "a.jsonl"
    assert log_path(None, {"TURN_LOG": "b.jsonl"}) == "b.jsonl"
    assert log_path(None, {}) == "turns.jsonl"
