"""python -m measure scripted [--spoken]: the scripted run, as a row for docs/results.md and a line for
each miss. Typed by default; --spoken says each line in Piper's voice, for the speech model to hear.

python -m measure recipes [--faults] [LINK...]: counts for recipes shared in Mealie. It prints no link
and, without --faults, none of a recipe's text, which belongs to its website.
"""

import argparse
import sys
import tomllib
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import TextIO

from mealie import share
from measure.recipes import check
from measure.scripted import Result, spoken_run, typed_run

HEADINGS = (
    *("Date", "Version", "Kind", "Recipe", "Voice and device"),
    *("Right step", "Quantity", "Timers", "Made-up answers", "Longest wait"),
)
RECIPE_HEADINGS = (
    *("Recipe", "Website", "Steps loaded", "Ingredients loaded", "Asked for, own line given"),
    *("Lines with an amount it can't say", "Times the timer can't use"),
    *("Steps with several times", "Made-up replies"),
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


def _check_recipes(links: list[str], faults: bool, stdin: TextIO, stdout: TextIO, stderr: TextIO) -> int:
    """0 when every recipe loads whole and every reply is from it. The other faults are only counted."""
    if not links:
        stderr.write("Paste each recipe's shared link on one line, then press Ctrl-D.\n")
        links = [line.strip() for line in stdin if line.strip()]
    if not links:
        stderr.write("measure: no link was given\n")
        return 2
    stdout.write(f"{_table_row(RECIPE_HEADINGS)}\n{_table_row(['---'] * len(RECIPE_HEADINGS))}\n")
    code = 0
    for number, link in enumerate(links, 1):
        try:
            c = share.read_as(check, link)
        except share.CannotRead as problem:
            stderr.write(f"{number}: not loaded: {problem}\n")
            code = 1
            continue
        steps, lines = f"{c.steps} of {c.mealie_steps}", f"{c.ingredients} of {c.mealie_ingredients}"
        counts = (f"{c.own_line} of {c.ingredients}", str(c.unsaid), str(c.untimed), str(c.several), str(c.made_up))
        stdout.write(_table_row([str(number), c.website, steps, lines, *counts]) + "\n")
        if faults:
            stdout.writelines(f"{number}: {fault}\n" for fault in c.faults)
        if not c.is_whole or c.made_up:
            code = 1
    return code


def main(
    argv: list[str] | None = None,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
    stdin: TextIO = sys.stdin,
) -> int:
    parser = argparse.ArgumentParser(prog="python -m measure", description="Measure the assistant.")
    commands = parser.add_subparsers(dest="command", required=True)
    scripted = commands.add_parser("scripted", help="a fixed conversation with known right answers")
    scripted.add_argument("--spoken", action="store_true", help="say each line in Piper's voice, not typed")
    recipes = commands.add_parser("recipes", help="what the assistant makes of recipes shared in Mealie")
    recipes.add_argument("links", nargs="*", metavar="link", help="made with Share in Mealie; with none, they are read")
    recipes.add_argument("--faults", action="store_true", help="also show the text of each fault")
    args = parser.parse_args(argv)
    if args.command == "recipes":
        return _check_recipes(args.links, args.faults, stdin, stdout, stderr)
    result = _in_pipers_voice() if args.spoken else typed_run()
    voice = "Piper's voice, no microphone" if args.spoken else "Typed"
    stdout.write(f"{_table_row(HEADINGS)}\n{_row(result, voice)}\n")
    stdout.writelines(f"missed: {miss}\n" for miss in result.misses)
    return 0


if __name__ == "__main__":
    sys.exit(main())
