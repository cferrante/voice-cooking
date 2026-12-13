"""Start, stop and status, the port setting, and who may connect: AC 7 and AC 10 of step 002
(row 002.3; decisions 014 and 018). The agent runs as a real process on a spare port."""

import json
import socket
import subprocess
import sys
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest
from websockets.exceptions import InvalidStatus
from websockets.sync.client import connect

from voice.control import DEFAULT_PORT, SettingError, port_from

ROOT = Path(__file__).resolve().parent.parent


def spare_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def voice(command: str, port: int, state: Path) -> subprocess.CompletedProcess[str]:
    env = {"PATH": "/usr/bin:/bin", "VOICE_PORT": str(port), "VOICE_STATE_DIR": str(state)}
    return subprocess.run(
        [sys.executable, "-B", "-m", "voice", command],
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


def listening_addresses(port: int) -> set[str]:
    """The local addresses listening on a TCP port, from the kernel's socket tables."""
    found = set()
    for table in ("/proc/net/tcp", "/proc/net/tcp6"):
        for line in Path(table).read_text().splitlines()[1:]:
            local, state = line.split()[1], line.split()[3]
            address, hex_port = local.rsplit(":", 1)
            if state == "0A" and int(hex_port, 16) == port:  # 0A: listening
                found.add(address)
    return found


def test_listens_on_loopback_only(agent: int) -> None:  # AC 10
    addresses = listening_addresses(agent)
    assert addresses, "nothing is listening on the agent's port"
    loopback = {"0100007F", "00000000000000000000000001000000"}  # 127.0.0.1 and ::1
    assert addresses <= loopback, f"listening beyond loopback: {addresses}"


def test_own_page_origin_connects(agent: int) -> None:  # AC 10
    for origin in (f"http://localhost:{agent}", f"http://127.0.0.1:{agent}"):
        with connect(f"ws://127.0.0.1:{agent}/ws", origin=origin, open_timeout=5):  # type: ignore[arg-type]
            pass


def test_the_page_loads_its_capture_script(agent: int) -> None:  # AC 1
    with urllib.request.urlopen(f"http://127.0.0.1:{agent}/capture.js") as script:
        assert script.status == 200 and "javascript" in script.headers["Content-Type"]
        assert b'registerProcessor("capture"' in script.read()


def test_the_websocket_reaches_the_pipeline(agent: int) -> None:  # AC 1
    with connect(f"ws://127.0.0.1:{agent}/ws", origin=f"http://localhost:{agent}", open_timeout=5) as ws:  # type: ignore[arg-type]
        ws.send(b"\x00\x00" * 160)  # 10 ms of silence: audio is accepted
        ws.send('{"type": "ping", "t": 42}')
        assert json.loads(ws.recv(timeout=10)) == {"type": "pong", "t": 42}


@pytest.mark.parametrize("origin", ["http://evil.example", "http://localhost:1", None])
def test_any_other_origin_is_refused(agent: int, origin: str | None) -> None:  # AC 10
    with pytest.raises(InvalidStatus) as refused:
        with connect(f"ws://127.0.0.1:{agent}/ws", origin=origin, open_timeout=5):  # type: ignore[arg-type]
            pass
    assert refused.value.response.status_code == 403
