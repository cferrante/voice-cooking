"""A whole session through the real command, python3 -m cooking: AC 1 and 12 of step 001."""

import io
import json
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from cooking.__main__ import main
from cooking.recipe import SCRAMBLED_EGGS
from mealie import share
from tests.mealie_server import OTHER_ID, SHARE_ID, mealie_server

ROOT = Path(__file__).resolve().parent.parent
N = len(SCRAMBLED_EGGS.steps)
SCRIPT = "next\nnext\nback\nrepeat\nhow much butter?\n" + "next\n" * N


def test_a_scripted_session_reaches_the_last_step(tmp_path: Path) -> None:  # AC 12
    log = tmp_path / "turns.jsonl"
    done = subprocess.run(
        [sys.executable, "-B", "-m", "cooking"],
        input=SCRIPT,
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PATH": os.environ.get("PATH", ""), "TURN_LOG": str(log)},
        timeout=30,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    replies = done.stdout.splitlines()
    assert replies[0].startswith(SCRAMBLED_EGGS.title)  # AC 1
    assert "The ingredient list says: 2 tablespoons butter." in replies
    assert replies[-1].endswith(f"Step {N} of {N}: {SCRAMBLED_EGGS.steps[-1]}")
    turns = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert len(turns) == SCRIPT.count("\n")
    assert turns[-1]["step_after"] == N


def test_a_session_follows_a_recipe_from_a_shared_link(tmp_path: Path) -> None:  # step 008, AC 1, AC 4
    log, out = tmp_path / "turns.jsonl", io.StringIO()
    with mealie_server() as mealie:

        def typed() -> Iterator[str]:
            mealie.shutdown()  # Mealie stops once the session has begun
            yield from ["how much oats?\n", "next\n"]

        assert main(["--log", str(log), "--recipe", mealie.link()], stdin=typed(), stdout=out) == 0
        assert len(mealie.asked) == 1
    assert out.getvalue().splitlines() == [
        "Porridge. Step 1 of 2: Mix the oats and the milk.",
        "The ingredient list says: ¹/₂ cup oats.",
        "Step 2 of 2: Simmer for 5 minutes.",
    ]
    assert SHARE_ID not in log.read_text(encoding="utf-8")  # AC 18


def test_a_link_that_cant_be_read_starts_nothing(tmp_path: Path) -> None:  # step 008, AC 20, AC 21
    log, out, err = tmp_path / "turns.jsonl", io.StringIO(), io.StringIO()
    with mealie_server() as mealie:
        status = main(["--log", str(log), "--recipe", mealie.link(OTHER_ID)], stdin=["next\n"], stdout=out, stderr=err)
    assert (status, out.getvalue(), log.exists()) == (2, "", False)
    assert err.getvalue().startswith("cooking: Mealie doesn't know this link.")
    assert main(["--log", str(log), "--recipe", ""], stdin=[], stdout=out, stderr=err) == 2


def test_with_no_link_mealie_isnt_asked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:  # step 008, AC 2
    monkeypatch.setattr(share, "read", lambda *_: pytest.fail("Mealie was asked"))
    out = io.StringIO()
    assert main(["--log", str(tmp_path / "turns.jsonl")], stdin=[], stdout=out) == 0
    assert out.getvalue().startswith(SCRAMBLED_EGGS.title)
