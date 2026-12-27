"""Finding the agent's process on both systems: AC 8, 9 and 10 of step 007. macOS has no /proc, so
the commands run here with it hidden, and once more with it there."""

import io
import os
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

import pytest

from tests.test_voice_control import spare_port, voice
from voice import control

Command = Callable[[dict[str, str], io.StringIO, io.StringIO], int]


@pytest.fixture(params=["with /proc", "without /proc"], autouse=True)
def system(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    if request.param == "with /proc":
        return
    real_exists, real_read = Path.exists, Path.read_bytes

    def exists(path: Path, **more: bool) -> bool:
        return not str(path).startswith("/proc") and real_exists(path, **more)

    def read_bytes(path: Path) -> bytes:
        if str(path).startswith("/proc"):
            raise FileNotFoundError(path)
        return real_read(path)

    monkeypatch.setattr(Path, "exists", exists)
    monkeypatch.setattr(Path, "read_bytes", read_bytes)


def run(command: Command, environ: dict[str, str]) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    code = command(environ, out, err)
    return code, out.getvalue() + err.getvalue()


@pytest.fixture
def environ(tmp_path: Path) -> dict[str, str]:
    return {**os.environ, "VOICE_PORT": str(spare_port()), "VOICE_STATE_DIR": str(tmp_path)}


def test_the_agent_is_found_then_stopped(environ: dict[str, str]) -> None:  # AC 8, AC 9
    port, state = int(environ["VOICE_PORT"]), Path(environ["VOICE_STATE_DIR"])
    started = voice("start", port, state)  # its own process, as a person runs it
    assert started.returncode == 0, started.stderr
    pid = int((state / "agent.pid").read_text())
    try:
        code, said = run(control.status, environ)
        assert code == 0 and f"running at http://localhost:{port}" in said
        code, said = run(control.stop, environ)
        assert code == 0 and f"stopped (pid {pid})" in said
        assert control.port_is_free(port)
        code, said = run(control.status, environ)
        assert code == 1 and "not running" in said
    finally:
        if not control.port_is_free(port):
            os.kill(pid, 9)


def test_another_program_with_the_recorded_id_is_left_alone(environ: dict[str, str]) -> None:  # AC 10
    # Its command line holds both words the agent's has, in another place.
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", "voice", "serve", "notes.txt"])
    try:
        (Path(environ["VOICE_STATE_DIR"]) / "agent.pid").write_text(f"{other.pid}\n")
        code, said = run(control.status, environ)
        assert code == 1 and "not running" in said
        code, said = run(control.stop, environ)
        assert code == 0 and "not running" in said
        time.sleep(0.2)
        assert other.poll() is None, "stop ended a program that isn't the agent"
    finally:
        other.kill()
        other.wait()


def test_an_agent_that_ended_is_not_running(environ: dict[str, str]) -> None:  # AC 9
    # Ended, but not yet collected by its parent: the system still lists it.
    ended = subprocess.Popen([sys.executable, "-c", "pass", "-m", "voice", "serve"])
    try:
        os.waitid(os.P_PID, ended.pid, os.WEXITED | os.WNOWAIT)
        (Path(environ["VOICE_STATE_DIR"]) / "agent.pid").write_text(f"{ended.pid}\n")
        code, said = run(control.status, environ)
        assert code == 1 and "not running" in said
        before = time.monotonic()
        code, said = run(control.stop, environ)
        assert code == 0 and "not running" in said
        assert time.monotonic() - before < 5, "stop waited for a process that had ended"
    finally:
        ended.wait()


def test_an_agent_on_another_port_is_found_there(environ: dict[str, str]) -> None:
    started = voice("start", int(environ["VOICE_PORT"]), Path(environ["VOICE_STATE_DIR"]))
    try:
        assert started.returncode == 0, started.stderr
        elsewhere = {**environ, "VOICE_PORT": str(spare_port())}
        code, said = run(control.status, elsewhere)
        assert (code, f"http://localhost:{environ['VOICE_PORT']} " in said) == (0, True), said
    finally:
        run(control.stop, environ)
    assert run(control.status, environ) == (1, "voice: not running\n")
