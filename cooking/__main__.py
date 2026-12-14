"""Text mode: commands one per line on standard input, replies on standard output.

Run: python3 -m cooking [--log PATH]. The turn log path is --log, else TURN_LOG, else
./turns.jsonl (decision 008).
"""

import argparse
import contextlib
import os
import sys
import time
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from typing import TextIO

from cooking.commands import respond
from cooking.recipe import SCRAMBLED_EGGS
from cooking.session import Session
from cooking.turnlog import Turn

DEFAULT_LOG = "turns.jsonl"


def log_path(flag: str | None, environ: Mapping[str, str]) -> str:
    return flag or environ.get("TURN_LOG") or DEFAULT_LOG


def main(
    argv: list[str] | None = None,
    stdin: Iterable[str] = sys.stdin,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
    environ: Mapping[str, str] = os.environ,
) -> int:
    """Run one session; the edges are arguments so tests can drive it (decision 006)."""
    parser = argparse.ArgumentParser(prog="python3 -m cooking", description="A cooking session in text mode.")
    parser.add_argument("--log", help=f"turn log file (default: TURN_LOG, else ./{DEFAULT_LOG})")
    args = parser.parse_args(argv)
    path = log_path(args.log, environ)
    try:
        # Held open for the whole session. A byte that isn't UTF-8 reaches here as a lone
        # surrogate; it is logged as an escape rather than ending the session.
        log = open(path, "a", encoding="utf-8", errors="backslashreplace")
    except OSError as e:
        stderr.write(f"cooking: can't write the turn log {path}: {e.strerror}\n")
        return 2
    session = Session(SCRAMBLED_EGGS)
    stdout.write(session.start().text + "\n")
    try:
        for raw in stdin:
            said = raw.rstrip("\n")
            began, before = time.perf_counter_ns(), session.step
            reply = respond(session, said, now_ns=time.monotonic_ns())
            matched = time.perf_counter_ns()
            stdout.write(reply.text + "\n")
            stdout.flush()
            ended = time.perf_counter_ns()
            turn = Turn(
                time=datetime.now(UTC).isoformat(),
                input=said,
                action=reply.action,
                reply=reply.text,
                step_before=before,
                step_after=session.step,
                match_us=(matched - began) // 1000,
                turn_us=(ended - began) // 1000,
            )
            try:
                log.write(turn.line())
                log.flush()
            except OSError as e:  # disk full, mount gone: stop rather than run unlogged
                stderr.write(f"cooking: can't write the turn log {path}: {e.strerror}\n")
                return 2
    finally:
        with contextlib.suppress(OSError):  # a failed write leaves data that close can't flush
            log.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
