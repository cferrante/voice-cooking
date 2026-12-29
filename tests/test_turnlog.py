"""The turn log, one JSON line per turn: AC 10-11 of step 001 and AC 5 of step 002 (decision 008)."""

import io
import itertools
import json
import re
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest

from cooking.__main__ import log_path, main
from cooking.turnlog import Turn
from tests.mealie_server import SHARE_ID, mealie_server

RFC3339 = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?(Z|[+-]\d\d:\d\d)")
FIELDS = {"time", "recipe", "input", "action", "reply", "step_before", "step_after", "match_us", "turn_us", "source"}
VOICE_FIELDS = FIELDS | {"stt_us", "reply_start_us"}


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
        assert turn["source"] == "text"  # step 002, AC 5
    assert [(t["input"], t["action"], t["step_before"], t["step_after"]) for t in turns] == [
        ("next", "next", 1, 2),
        ("how much butter", "how_much", 2, 2),
        ("sing", "unknown", 2, 2),
    ]
    assert turns[1]["reply"] == "The ingredient list says: 2 tablespoons butter."


def test_every_line_names_the_recipe_and_none_holds_its_link(tmp_path: Path) -> None:  # step 008, AC 18
    log = tmp_path / "turns.jsonl"
    ticks = itertools.count(0, 4_000_000_000_000)  # each command comes over an hour after the last
    with mealie_server() as mealie:
        argv = ["--log", str(log), "--recipe", mealie.link()]
        said = io.StringIO("next\nstart the timer\nhow much oats?\n")
        assert main(argv, said, io.StringIO(), io.StringIO(), {}, clock_ns=lambda: next(ticks)) == 0
    text = log.read_text(encoding="utf-8")
    turns = [json.loads(line) for line in text.splitlines()]
    assert [turn["source"] for turn in turns] == ["text", "text", "timer", "text"]
    assert {turn["recipe"] for turn in turns} == {"Porridge"}
    assert SHARE_ID not in text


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


def a_turn(**overrides: object) -> Turn:
    fields: dict[str, object] = {
        "time": "2026-12-13T10:00:00+00:00",
        "recipe": "Scrambled eggs",
        "input": "next",
        "action": "next",
        "reply": "Step 2 of 6: ...",
        "step_before": 1,
        "step_after": 2,
        "match_us": 5,
        "turn_us": 9,
    }
    return Turn(**(fields | overrides))  # type: ignore[arg-type]


def test_a_text_line_names_its_source_and_holds_no_voice_timings() -> None:  # AC 5
    line = json.loads(a_turn().line())
    assert set(line) == FIELDS and line["source"] == "text"


def test_a_voice_line_holds_its_speech_timings() -> None:  # AC 5
    line = json.loads(a_turn(source="voice", stt_us=180_000, reply_start_us=420_000).line())
    assert set(line) == VOICE_FIELDS
    assert (line["source"], line["stt_us"], line["reply_start_us"]) == ("voice", 180_000, 420_000)


@pytest.mark.parametrize(
    "bad",
    [
        {"source": "voice", "reply_start_us": 1},  # no stt_us
        {"source": "voice", "stt_us": 1},  # no reply_start_us
        {"source": "text", "stt_us": 1},  # a speech timing on a typed line
        {"source": "radio"},
        {"source": "voice", "stt_us": -1, "reply_start_us": 1},
    ],
)
def test_a_line_with_the_wrong_timings_for_its_source_is_refused(bad: dict[str, object]) -> None:  # AC 5
    with pytest.raises(ValueError):
        a_turn(**bad)
