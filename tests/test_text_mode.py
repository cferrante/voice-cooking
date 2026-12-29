"""A whole session through the real command, python3 -m cooking: AC 1 and 12 of step 001."""

import json
import os
import subprocess
import sys
from pathlib import Path

from cooking.recipe import SCRAMBLED_EGGS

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
