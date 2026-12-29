"""python -m measure scripted [--spoken]: the scripted run, as a row for docs/results.md and a line for
each miss. Typed by default; --spoken says each line in Piper's voice, for the speech model to hear.
"""

import argparse
import sys
import tomllib
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import TextIO

from measure.scripted import Result, spoken_run, typed_run

HEADINGS = (
    *("Date", "Version", "Kind", "Recipe", "Voice and device"),
    *("Right step", "Quantity", "Timers", "Made-up answers", "Longest wait"),
)


def version() -> str:
    project = Path(__file__).resolve().parent.parent / "pyproject.toml"
    return str(tomllib.loads(project.read_text(encoding="utf-8"))["project"]["version"])


def _table_row(cells: Iterable[str]) -> str:
    return f"| {' | '.join(cells)} |"


def _row(result: Result, voice: str) -> str:
    c = result.counts
    wait = "Not measured" if c.longest_wait_us is None else f"{c.longest_wait_us / 1e6:.1f} s"
    cells = [
        *(f"{datetime.now(UTC):%Y-%m-%d}", version(), "Scripted", "Built-in eggs", voice),
        *(f"{c.step} of {c.steps}", f"{c.quantity} of {c.quantities}", f"{c.timer} of {c.timers}"),
        *(str(c.made_up), wait),
    ]
    return _table_row(cells)


def _in_pipers_voice() -> Result:
    # Loaded here, so that the typed run needs no speech model.
    from voice.stt_whisper import WhisperTranscriber
    from voice.tts_piper import PiperSynthesizer

    cook = PiperSynthesizer.installed(steady=True)  # says each line the same way every run
    return spoken_run(cook, PiperSynthesizer.installed(), WhisperTranscriber.installed(), rest_s=0.5)


def main(argv: list[str] | None = None, stdout: TextIO = sys.stdout) -> int:
    parser = argparse.ArgumentParser(prog="python -m measure", description="Measure the assistant.")
    commands = parser.add_subparsers(dest="command", required=True)
    scripted = commands.add_parser("scripted", help="a fixed conversation with known right answers")
    scripted.add_argument("--spoken", action="store_true", help="say each line in Piper's voice, not typed")
    args = parser.parse_args(argv)
    result = _in_pipers_voice() if args.spoken else typed_run()
    voice = "Piper's voice, no microphone" if args.spoken else "Typed"
    stdout.write(f"{_table_row(HEADINGS)}\n{_row(result, voice)}\n")
    stdout.writelines(f"missed: {miss}\n" for miss in result.misses)
    return 0


if __name__ == "__main__":
    sys.exit(main())
