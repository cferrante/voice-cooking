"""AC 8: no connection leaves the machine. The checker lists a process's sockets from /proc; it is
shown to catch an outside connection, then the real agent is watched through spoken turns."""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from websockets.sync.client import connect

from measure.speech import spoken
from tests.connections import READERS, listening_on, outside_connections
from voice.wire import SAMPLE_RATE

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("reader", READERS)
def test_the_checker_sees_an_outside_connection(reader: str) -> None:  # AC 8
    # UDP: connecting sets the far end without sending a packet, so this needs no network.
    # 192.0.2.1 is reserved for documentation (RFC 5737) and is never a real host.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as away:
        away.connect(("192.0.2.1", 9))
        assert ("udp", "192.0.2.1", 9) in {c[:3] for c in outside_connections(os.getpid(), reader)}


@pytest.mark.parametrize("reader", READERS)
def test_the_checker_passes_loopback_and_listening_sockets(reader: str) -> None:  # AC 8
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        with socket.create_connection(server.getsockname()):
            assert outside_connections(os.getpid(), reader) == set()


@pytest.mark.parametrize("reader", READERS)
def test_the_checker_fails_when_it_cannot_look(reader: str) -> None:  # AC 8
    ended = subprocess.Popen([sys.executable, "-c", "pass"])
    ended.wait()
    with pytest.raises(OSError):  # never an empty answer, which would read as "no connection"
        outside_connections(ended.pid, reader)


@pytest.mark.parametrize("reader", READERS)
@pytest.mark.parametrize(("bound", "loopback"), [("127.0.0.1", True), ("0.0.0.0", False)])
def test_the_checker_names_the_listening_address(reader: str, bound: str, loopback: bool) -> None:  # AC 10
    with socket.socket() as server:
        server.bind((bound, 0))
        server.listen()
        found = listening_on(server.getsockname()[1], reader)
    assert len(found) == 1 and all(a.is_loopback for a in found) is loopback


def test_importing_voice_turns_off_onnxruntime_telemetry() -> None:  # AC 8, decision 021
    # A fresh process, its environment asking for the telemetry: the package must override it.
    env = {"PATH": os.environ["PATH"], "ORT_DISABLE_TELEMETRY": "0"}
    code = "import os, voice; print(os.environ.get('ORT_DISABLE_TELEMETRY'))"
    out = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=env, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "1"


# onnxruntime's telemetry connects about 7 s after its import (decision 021): watch longer.
WATCH_S = 15


@pytest.mark.model
def test_the_agent_makes_no_outside_connection(tmp_path: Path) -> None:  # AC 8
    from voice.tts_piper import PiperSynthesizer

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])
    # The test's own environment, as a cook's shell would give (mise's trust in CI is one of
    # its variables), with the telemetry asked for: pytest has already imported voice, which
    # set it to 1, and the agent must turn it off itself (decision 021).
    env = {
        **os.environ,
        "ORT_DISABLE_TELEMETRY": "0",
        "VOICE_PORT": str(port),
        "VOICE_STATE_DIR": str(tmp_path / "state"),
        "TURN_LOG": str(tmp_path / "turns.jsonl"),
    }
    voice = [sys.executable, "-B", "-m", "voice"]
    started = subprocess.run([*voice, "start"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
    assert started.returncode == 0, started.stderr
    agent = int((tmp_path / "state" / "agent.pid").read_text())
    began = time.monotonic()
    seen: set[tuple[str, str, int, str]] = set()
    try:
        piper = PiperSynthesizer.installed()
        with connect(f"ws://127.0.0.1:{port}/ws", origin=f"http://localhost:{port}", open_timeout=60) as ws:
            for turn, said in enumerate(("next", "how much butter?", "repeat"), start=1):
                pcm = spoken(said, piper) + b"\x00\x00" * SAMPLE_RATE
                chunk = SAMPLE_RATE // 50 * 2
                for i in range(0, len(pcm), chunk):
                    ws.send(pcm[i : i + chunk])
                    if i % (chunk * 10) == 0:  # every 0.2 s of speech
                        seen |= outside_connections(agent)
                    time.sleep(0.005)
                deadline = time.monotonic() + 30
                while len(_lines(tmp_path)) < turn and time.monotonic() < deadline:
                    try:
                        ws.recv(timeout=0.2)  # the reply, until its turn is logged
                    except TimeoutError:
                        pass
                    seen |= outside_connections(agent)
        while time.monotonic() - began < WATCH_S:
            seen |= outside_connections(agent)
            time.sleep(0.25)
    except Exception as error:  # the agent's log says why it dropped the connection
        log = tmp_path / "state" / "agent.log"
        error.add_note("agent log:\n" + (log.read_text() if log.exists() else "(none)"))
        raise
    finally:
        subprocess.run([*voice, "stop"], cwd=ROOT, env=env, capture_output=True, timeout=30)
    assert len(_lines(tmp_path)) == 3, "the agent didn't answer three spoken turns"
    assert seen == set(), f"connections leaving the machine: {sorted(seen)}"


def _lines(tmp_path: Path) -> list[str]:
    log = tmp_path / "turns.jsonl"
    return log.read_text().splitlines() if log.exists() else []
