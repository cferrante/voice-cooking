"""Start, stop and status, the port setting, and who may connect: AC 7 and AC 10 of step 002
(decisions 014 and 018). The agent runs as a real process on a spare port."""

import os
import socket
import subprocess
import sys
import urllib.request
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

import pytest
from websockets.exceptions import InvalidStatus
from websockets.sync.client import connect

from tests.connections import listening_on
from voice.control import DEFAULT_PORT, SettingError, answers, port_from

ROOT = Path(__file__).resolve().parent.parent


def spare_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def voice(command: str, port: int, state: Path, *rest: str, **more: str) -> subprocess.CompletedProcess[str]:
    # The real PATH: start finds the models through mise. HOME and mise's own settings (CI trusts
    # the repo through one) too, so mise reads the same installs as a cook's shell.
    keep = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME") or k.startswith("MISE_")}
    env = {**keep, "VOICE_PORT": str(port), "VOICE_STATE_DIR": str(state), **more}
    return subprocess.run(
        [sys.executable, "-B", "-m", "voice", command, *rest],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


@pytest.fixture(scope="module")
def agent(tmp_path_factory: pytest.TempPathFactory) -> Iterator[int]:
    """One agent for the tests that only look at it; stopped at the end."""
    port, state = spare_port(), tmp_path_factory.mktemp("state")
    started = voice("start", port, state)
    assert started.returncode == 0, started.stderr
    yield port
    voice("stop", port, state)


def test_port_setting() -> None:  # AC 7
    assert port_from({}) == DEFAULT_PORT == 7890
    assert port_from({"VOICE_PORT": "7999"}) == 7999
    assert port_from({"VOICE_PORT": ""}) == DEFAULT_PORT
    for bad in ("abc", "0", "65536"):
        with pytest.raises(SettingError, match="VOICE_PORT"):
            port_from({"VOICE_PORT": bad})


def test_start_status_stop(tmp_path: Path) -> None:  # AC 7
    port = spare_port()
    started = voice("start", port, tmp_path)
    assert started.returncode == 0, started.stderr
    assert f"http://localhost:{port}" in started.stdout
    status = voice("status", port, tmp_path)
    assert status.returncode == 0 and "running" in status.stdout
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as page:
        assert page.status == 200 and "text/html" in page.headers["Content-Type"]
    stopped = voice("stop", port, tmp_path)
    assert stopped.returncode == 0, stopped.stderr
    after = voice("status", port, tmp_path)
    assert after.returncode != 0 and "not running" in after.stdout
    with pytest.raises(OSError):
        socket.create_connection(("127.0.0.1", port), timeout=1).close()


def test_start_fails_naming_a_taken_port(tmp_path: Path) -> None:  # AC 7
    with socket.socket() as taken:
        taken.bind(("127.0.0.1", 0))
        taken.listen()
        port = int(taken.getsockname()[1])
        started = voice("start", port, tmp_path)
    assert started.returncode != 0
    assert str(port) in started.stderr and "VOICE_PORT" in started.stderr
    assert not (tmp_path / "agent.pid").exists()


def test_start_fails_when_a_model_is_missing(tmp_path: Path) -> None:  # AC 15
    port, state = spare_port(), tmp_path / "state"
    try:
        # mise reads its installs from MISE_DATA_DIR: an empty one is a clone before make setup.
        started = voice("start", port, state, MISE_DATA_DIR=str(tmp_path / "no-installs"))
        assert started.returncode != 0
        assert "make setup" in started.stderr and "http:whisper-base-en-model" in started.stderr
        assert not (state / "agent.pid").exists()
        with pytest.raises(OSError):  # nothing was started on the port
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
    finally:
        voice("stop", port, state)  # if start wrongly launched one, it doesn't outlive the test


def test_listens_on_loopback_only(agent: int) -> None:  # AC 10
    addresses = listening_on(agent)
    assert addresses, "nothing is listening on the agent's port"
    assert all(a.is_loopback for a in addresses), f"listening beyond loopback: {addresses}"


def test_the_page_loads_its_capture_script(agent: int) -> None:  # AC 1
    with urllib.request.urlopen(f"http://127.0.0.1:{agent}/capture.js") as script:
        assert script.status == 200 and "javascript" in script.headers["Content-Type"]
        assert b'registerProcessor("capture"' in script.read()


@pytest.mark.parametrize("origin", ["http://evil.example", "http://localhost:1", None])
def test_any_other_origin_is_refused(agent: int, origin: str | None) -> None:  # AC 10
    with pytest.raises(InvalidStatus) as refused:
        with connect(f"ws://127.0.0.1:{agent}/ws", origin=origin, open_timeout=5):  # type: ignore[arg-type]
            pass
    assert refused.value.response.status_code == 403


def test_the_agents_own_address_is_never_asked_through_a_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    class Healthy(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()

        def log_message(self, format: str, *args: object) -> None:
            pass

    for name in ("http_proxy", "HTTP_PROXY"):
        monkeypatch.setenv(name, "http://127.0.0.1:9")  # nothing listens there
    for name in ("no_proxy", "NO_PROXY"):
        monkeypatch.delenv(name, raising=False)
    # Python keeps the proxy settings of a process's first request; forget those of earlier tests.
    monkeypatch.setattr(urllib.request, "_opener", None)
    with HTTPServer(("127.0.0.1", 0), Healthy) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            assert answers(server.server_port)
        finally:
            server.shutdown()
