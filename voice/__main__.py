"""The voice agent's commands: python -m voice start ["<link>"] | stop | status (decision 014). The link
is a recipe shared in Mealie (decision 035); with none, the built-in recipe is used.

The port is VOICE_PORT (default 7890); the process ID and the agent's log go in VOICE_STATE_DIR
(default .voice/ in the clone). `serve` runs the agent in the foreground; `start` runs it in the
background.
"""

import argparse
import os
import sys
from collections.abc import Mapping
from typing import BinaryIO, TextIO

from cooking.recipe import SCRAMBLED_EGGS
from voice import control


def main(
    argv: list[str] | None = None,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
    environ: Mapping[str, str] = os.environ,
    stdin: BinaryIO = sys.stdin.buffer,
) -> int:
    parser = argparse.ArgumentParser(prog="python -m voice", description="The voice cooking agent.")
    parser.add_argument("command", choices=["start", "stop", "status", "serve"])
    parser.add_argument("link", nargs="?", help="for start: a link made with Share in Mealie")
    args = parser.parse_args(argv)
    if args.link is not None and args.command != "start":
        parser.error("only start takes a link")
    try:
        if args.command == "serve":
            from voice import web  # loaded only here, so start, stop and status stay light

            handed = environ.get(control.RECIPE_SETTING) == "stdin"
            web.serve(control.port_from(environ), control.taken_over(stdin) if handed else SCRAMBLED_EGGS)
            return 0
        if args.command == "start":
            return control.start(environ, stdout, stderr, args.link)
        commands = {"stop": control.stop, "status": control.status}
        return commands[args.command](environ, stdout, stderr)
    except control.SettingError as problem:
        stderr.write(f"voice: {problem}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
