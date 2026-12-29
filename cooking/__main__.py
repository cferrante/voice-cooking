"""Text mode: commands one per line on standard input, replies on standard output.

Run: python3 -m cooking [--log PATH] [--recipe LINK]. The turn log path is --log, else TURN_LOG,
else ./turns.jsonl (decision 008). LINK is a recipe shared in Mealie (decision 035); with none, the
built-in recipe is used and Mealie isn't asked.
"""

import argparse
import contextlib
import os
import sys
import time
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, datetime
from typing import TextIO

from cooking.commands import respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import Session
from cooking.turnlog import Turn
from mealie import share

DEFAULT_LOG = "turns.jsonl"


def log_path(flag: str | None, environ: Mapping[str, str]) -> str:
    return flag or environ.get("TURN_LOG") or DEFAULT_LOG


def main(
    argv: list[str] | None = None,
    stdin: Iterable[str] = sys.stdin,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
    environ: Mapping[str, str] = os.environ,
    clock_ns: Callable[[], int] = time.monotonic_ns,
) -> int:
    """Run one session; the edges are arguments so tests can drive it (decision 006). `clock_ns`
    is the monotonic clock the timer runs on (decision 025)."""
    parser = argparse.ArgumentParser(prog="python3 -m cooking", description="A cooking session in text mode.")
    parser.add_argument("--log", help=f"turn log file (default: TURN_LOG, else ./{DEFAULT_LOG})")
    parser.add_argument(
        "--recipe", metavar="LINK", help="a link made with Share in Mealie (default: the built-in recipe)"
    )
    args = parser.parse_args(argv)
    try:
        recipe = SCRAMBLED_EGGS if args.recipe is None else share.read(args.recipe)
    except share.CannotRead as e:
        stderr.write(f"cooking: {e}\n")
        return 2
    path = log_path(args.log, environ)
    try:
        # Held open for the whole session. A byte that isn't UTF-8 reaches here as a lone
        # surrogate; it is logged as an escape rather than ending the session.
        log = open(path, "a", encoding="utf-8", errors="backslashreplace")
    except OSError as e:
        stderr.write(f"cooking: can't write the turn log {path}: {e.strerror}\n")
        return 2
    session = Session(recipe)
    stdout.write(session.start().text + "\n")

    def write(turn: Turn) -> bool:
        try:
            log.write(turn.line())
            log.flush()
        except OSError as e:  # disk full, mount gone: stop rather than run unlogged
            stderr.write(f"cooking: can't write the turn log {path}: {e.strerror}\n")
            return False
        return True

    try:
        for raw in stdin:
            said = raw.rstrip("\n")
            now = clock_ns()
            # Text mode waits on the cook's typing, so a timer that ended meanwhile is told first.
            timer = session.timer
            if timer is not None and (done := session.timer_done(now)) is not None:
                stdout.write(done.text + "\n")
                stdout.flush()
                end = Turn.timer_done(
                    time=datetime.now(UTC).isoformat(),
                    recipe=recipe.title,
                    reply=done.text,
                    step=session.step,
                    timer_step=timer.step,
                )
                if not write(end):
                    return 2
            began, before = time.perf_counter_ns(), session.step
            reply = respond(session, said, now_ns=now)
            matched = time.perf_counter_ns()
            stdout.write(reply.text + "\n")
            stdout.flush()
            ended = time.perf_counter_ns()
            turn = Turn(
                time=datetime.now(UTC).isoformat(),
                recipe=recipe.title,
                input=said,
                action=reply.action,
                reply=reply.text,
                step_before=before,
                step_after=session.step,
                match_us=(matched - began) // 1000,
                turn_us=(ended - began) // 1000,
            )
            if not write(turn):
                return 2
    finally:
        with contextlib.suppress(OSError):  # a failed write leaves data that close can't flush
            log.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
