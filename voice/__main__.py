"""The voice agent's commands: python -m voice start | stop | status (decision 014).

The port is VOICE_PORT (default 7890); the process ID and the agent's log go in VOICE_STATE_DIR
(default .voice/ in the clone). `serve` runs the agent in the foreground; `start` runs it in the
background.
"""

import argparse
import os
import sys
from collections.abc import Mapping
from typing import TextIO

from voice import control


def main(
    argv: list[str] | None = None,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
    environ: Mapping[str, str] = os.environ,
) -> int:
    parser = argparse.ArgumentParser(prog="python -m voice", description="The voice cooking agent.")
    parser.add_argument("command", choices=["start", "stop", "status", "serve"])
    args = parser.parse_args(argv)
    try:
        if args.command == "serve":
            from voice import web  # loaded only here, so start, stop and status stay light

            web.serve(control.port_from(environ))
            return 0
        commands = {"start": control.start, "stop": control.stop, "status": control.status}
        return commands[args.command](environ, stdout, stderr)
    except control.SettingError as problem:
        stderr.write(f"voice: {problem}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
