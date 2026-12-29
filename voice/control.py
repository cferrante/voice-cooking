"""Start, stop and report on the voice agent (decision 014), and read its settings.

Standard library only. `start` checks that the speech models are installed, reads the recipe if it is
given a link (decision 036), launches `python -m voice serve` in the background, waits until it
answers, and records its process ID and the recipe's title in the state folder; `stop` and `status`
read them back. The link is in none of these, nor in the agent's command or settings: whoever has it
can read the recipe.
"""

import contextlib
import dataclasses
import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from collections.abc import Mapping
from pathlib import Path
from typing import IO, BinaryIO, TextIO

from cooking.recipe import SCRAMBLED_EGGS, Ingredient, Recipe
from mealie import share
from voice import models

DEFAULT_PORT = 7890
HOST = "127.0.0.1"  # loopback only (AC 10)
DEFAULT_STATE_DIR = ".voice"
START_TIMEOUT_S = 30.0
STOP_TIMEOUT_S = 10.0
ROOT = Path(__file__).resolve().parent.parent
# Asks this computer directly: a proxy setting, common at companies, would send even 127.0.0.1 away.
NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))
SERVE = ["-m", "voice", "serve"]  # how the agent's command line ends


RECIPE_SETTING = "VOICE_RECIPE"  # "stdin" from `start` to the agent: its recipe comes on standard input


class SettingError(ValueError):
    """A setting that can't be used; the message names it."""


def handed_over(recipe: Recipe) -> bytes:
    """The recipe as `start` gives it to the agent, which never asks Mealie itself."""
    return json.dumps(dataclasses.asdict(recipe)).encode()


def taken_over(given: BinaryIO) -> Recipe:
    try:
        fields = json.load(given)
    except ValueError:
        raise SettingError(f"{RECIPE_SETTING} is set, but no recipe was given") from None
    ingredients = tuple(Ingredient(**ingredient) for ingredient in fields["ingredients"])
    return Recipe(fields["title"], ingredients, tuple(fields["steps"]), id=fields["id"])


def port_from(environ: Mapping[str, str]) -> int:
    raw = environ.get("VOICE_PORT", "")
    if raw == "":
        return DEFAULT_PORT
    try:
        port = int(raw)
    except ValueError:
        raise SettingError(f"VOICE_PORT must be a port number, got {raw!r}") from None
    if not 1 <= port <= 65535:
        raise SettingError(f"VOICE_PORT must be between 1 and 65535, got {port}")
    return port


def state_dir_from(environ: Mapping[str, str]) -> Path:
    return Path(environ.get("VOICE_STATE_DIR") or ROOT / DEFAULT_STATE_DIR)


def port_is_free(port: int) -> bool:
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((HOST, port))
        except OSError:
            return False
    return True


def answers(port: int) -> bool:
    try:
        with NO_PROXY.open(f"http://{HOST}:{port}/health", timeout=1) as reply:
            return bool(reply.status == 200)
    except OSError:  # URLError is an OSError
        return False


def is_agent(pid: int) -> bool:
    """Whether this process is running the agent. `ps` is on Linux and macOS alike; one that has
    ended has no command line there, even before its parent collects it."""
    listed = subprocess.run(
        ["ps", "-ww", "-o", "command=", "-p", str(pid)], capture_output=True, text=True, check=False
    )
    return listed.stdout.split()[-len(SERVE) :] == SERVE


def agent_pid(state: Path) -> int | None:
    """The recorded process ID, if that process is still this agent; a stale record reads None."""
    try:
        pid = int((state / "agent.pid").read_text())
    except OSError, ValueError:
        return None
    return pid if is_agent(pid) else None


def agent_port(state: Path, environ: Mapping[str, str]) -> int:
    """The port the running agent was started on, which VOICE_PORT may no longer name."""
    try:
        return int((state / "agent.port").read_text())
    except OSError, ValueError:
        return port_from(environ)


def agent_recipe(state: Path) -> dict[str, str | None]:
    """The running recipe's title, and Mealie's own ID for it: none for the built-in one."""
    try:
        return dict(json.loads((state / "agent.recipe").read_text(encoding="utf-8")))
    except OSError, ValueError:  # an agent from before recipes were recorded
        return {}


def _named(recipe: Mapping[str, str | None]) -> str:
    return f', with the recipe "{recipe["title"]}"' if recipe.get("title") else ""


def _already_running(link: str | None, pid: int, environ: Mapping[str, str], out: TextIO, err: TextIO) -> int:
    """With a link to the recipe in use, its address, as `status` gives it. Any other changes nothing."""
    if link is None:
        err.write(f"voice: already running (pid {pid}); stop it first: python -m voice stop\n")
        return 1
    running = agent_recipe(state_dir_from(environ))
    if share.read(link).id == running.get("id"):
        return status(environ, out, err)
    err.write(f"voice: already running{_named(running)}. To change the recipe, stop it first: ./cook stop\n")
    return 1


def _give(agents_input: IO[bytes], recipe: bytes) -> None:
    with contextlib.suppress(BrokenPipeError), agents_input:  # an agent that has ended is found by `start`
        agents_input.write(recipe)


def start(environ: Mapping[str, str], out: TextIO, err: TextIO, link: str | None = None) -> int:
    try:
        return _start(environ, out, err, link)
    except share.CannotRead as problem:
        err.write(f"voice: {problem}\n")
        return 1


def _start(environ: Mapping[str, str], out: TextIO, err: TextIO, link: str | None) -> int:
    port, state = port_from(environ), state_dir_from(environ)
    running = agent_pid(state)
    if running is not None:
        return _already_running(link, running, environ, out, err)
    if not port_is_free(port):
        err.write(f"voice: port {port} is in use; set VOICE_PORT to a free port\n")
        return 1
    absent = models.missing()  # the agent loads them only when the page connects (AC 15)
    if absent:
        err.write(f"voice: speech models aren't installed ({', '.join(absent)}): run make setup\n")
        return 1
    recipe = SCRAMBLED_EGGS if link is None else share.read(link)
    state.mkdir(parents=True, exist_ok=True)
    log = state / "agent.log"
    with log.open("ab") as log_file:
        agent = subprocess.Popen(
            [sys.executable, "-B", *SERVE],
            cwd=ROOT,
            env={**environ, RECIPE_SETTING: "stdin"},
            stdin=subprocess.PIPE,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    # On a thread: a long recipe fills the pipe, and an agent that never reads it is given up below.
    threading.Thread(target=_give, args=(agent.stdin, handed_over(recipe)), daemon=True).start()
    deadline = time.monotonic() + START_TIMEOUT_S
    while not answers(port):
        if agent.poll() is not None or time.monotonic() > deadline:
            agent.kill()
            agent.wait()
            err.write(f"voice: the agent didn't start; see {log}\n")
            return 1
        time.sleep(0.1)
    (state / "agent.port").write_text(f"{port}\n")
    (state / "agent.pid").write_text(f"{agent.pid}\n")
    named = {"title": recipe.title, "id": recipe.id}
    (state / "agent.recipe").write_text(json.dumps(named) + "\n", encoding="utf-8")
    out.write(f"voice: serving http://localhost:{port} (pid {agent.pid}){_named(named)}\n")
    return 0


def stop(environ: Mapping[str, str], out: TextIO, err: TextIO) -> int:
    state = state_dir_from(environ)
    pid = agent_pid(state)
    (state / "agent.pid").unlink(missing_ok=True)
    (state / "agent.port").unlink(missing_ok=True)
    (state / "agent.recipe").unlink(missing_ok=True)
    if pid is None:
        out.write("voice: not running\n")
        return 0
    os.kill(pid, signal.SIGTERM)
    deadline = time.monotonic() + STOP_TIMEOUT_S
    while is_agent(pid) and time.monotonic() < deadline:
        time.sleep(0.1)
    if is_agent(pid):
        os.kill(pid, signal.SIGKILL)
    out.write(f"voice: stopped (pid {pid})\n")
    return 0


def status(environ: Mapping[str, str], out: TextIO, err: TextIO) -> int:
    state = state_dir_from(environ)
    pid, port = agent_pid(state), agent_port(state, environ)
    if pid is not None and answers(port):
        out.write(f"voice: running at http://localhost:{port} (pid {pid}){_named(agent_recipe(state))}\n")
        return 0
    out.write("voice: not running\n")
    return 1
