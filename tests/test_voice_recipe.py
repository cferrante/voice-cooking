"""The voice agent started with a recipe shared in Mealie: AC 1, 2, 4, 18, 20, 21 and 23 of step 008
(decisions 035 and 036). The agent runs as a real process; a stand-in server takes Mealie's place."""

import io
import json
import subprocess
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest

from cooking.recipe import SCRAMBLED_EGGS, Recipe
from cooking.session import Session
from mealie import share
from mealie.share import read
from tests.mealie_server import OTHER_ID, PORRIDGE, SHARE_ID, Handler, Server, mealie_server
from tests.test_voice_agent import page, until
from tests.test_voice_control import spare_port, voice
from voice import control, models, web
from voice.__main__ import main
from voice.control import RECIPE_SETTING, handed_over, port_is_free, taken_over


@dataclass
class Kitchen:
    mealie: Server
    port: int
    state: Path

    def voice(self, command: str, *rest: str, **settings: str) -> subprocess.CompletedProcess[str]:
        return voice(command, self.port, self.state, *rest, **settings)

    def pid(self) -> int:
        return int((self.state / "agent.pid").read_text())


@pytest.fixture
def kitchen(tmp_path: Path) -> Iterator[Kitchen]:
    with mealie_server() as mealie:
        new = Kitchen(mealie, spare_port(), tmp_path / "state")
        try:
            yield new
        finally:
            new.voice("stop")


def gives(**changes: object) -> Callable[[Handler], None]:
    return lambda h: h.reply(200, json.dumps(PORRIDGE | changes))


def test_the_agent_starts_with_the_recipe_and_keeps_no_link(kitchen: Kitchen) -> None:  # AC 1, AC 18, AC 23
    started = kitchen.voice("start", kitchen.mealie.link())
    assert started.returncode == 0, started.stderr
    address, pid = f"http://localhost:{kitchen.port}", kitchen.pid()
    assert started.stdout == f'voice: serving {address} (pid {pid}), with the recipe "Porridge"\n'
    assert kitchen.voice("status").stdout == f'voice: running at {address} (pid {pid}), with the recipe "Porridge"\n'

    listed = subprocess.run(["ps", "eww", "-p", str(pid)], capture_output=True, text=True, check=True)
    assert "voice serve" in listed.stdout and SHARE_ID not in listed.stdout  # its command and settings
    for kept in filter(Path.is_file, kitchen.state.rglob("*")):
        assert SHARE_ID not in kept.read_text(encoding="utf-8"), kept
    assert len(kitchen.mealie.asked) == 1

    # The same recipe again gives the address; another is refused, and the session goes on.
    again = kitchen.voice("start", kitchen.mealie.link())
    assert (again.returncode, again.stdout) == (0, kitchen.voice("status").stdout)
    kitchen.mealie.answer = gives(id="another", name="Soup")
    other = kitchen.voice("start", kitchen.mealie.link(OTHER_ID))
    assert other.returncode == 1 and other.stdout == ""
    assert '"Porridge"' in other.stderr and "./cook stop" in other.stderr
    assert kitchen.pid() == pid and kitchen.voice("status").returncode == 0

    kitchen.voice("stop")
    assert sorted(p.name for p in kitchen.state.iterdir()) == ["agent.log"]


def test_two_recipes_with_one_name_are_told_apart(kitchen: Kitchen) -> None:  # AC 23
    assert kitchen.voice("start", kitchen.mealie.link()).returncode == 0
    kitchen.mealie.answer = gives(id="another")
    assert kitchen.voice("start", kitchen.mealie.link(OTHER_ID)).returncode == 1


def test_with_no_link_it_starts_with_the_built_in_recipe(kitchen: Kitchen) -> None:  # AC 2, AC 23
    # A setting left over from elsewhere doesn't make the agent wait for a recipe.
    started = kitchen.voice("start", **{RECIPE_SETTING: "stdin"})
    assert started.returncode == 0, started.stderr
    assert f'with the recipe "{SCRAMBLED_EGGS.title}"' in started.stdout
    refused = kitchen.voice("start", kitchen.mealie.link())
    assert refused.returncode == 1 and f'"{SCRAMBLED_EGGS.title}"' in refused.stderr


def test_a_link_that_cant_be_read_starts_nothing(kitchen: Kitchen) -> None:  # AC 20, AC 21
    for link, message in (
        ("porridge", "isn't a link to a shared recipe"),
        ("", "isn't a link to a shared recipe"),
        (kitchen.mealie.link(OTHER_ID), "may have expired"),
    ):
        refused = kitchen.voice("start", link)
        assert refused.returncode == 1 and refused.stdout == ""
        assert refused.stderr.startswith("voice: ") and message in refused.stderr
    assert port_is_free(kitchen.port) and not kitchen.state.exists()


def test_a_bad_link_leaves_a_session_running(kitchen: Kitchen) -> None:  # AC 23
    assert kitchen.voice("start", kitchen.mealie.link()).returncode == 0
    refused = kitchen.voice("start", kitchen.mealie.link(OTHER_ID))
    assert refused.returncode == 1 and "may have expired" in refused.stderr
    assert kitchen.voice("status").returncode == 0


def test_a_very_long_recipe_is_handed_over(kitchen: Kitchen) -> None:  # AC 1
    kitchen.mealie.answer = gives(recipeInstructions=[{"title": "", "text": "Stir it. " * 100} for _ in range(1000)])
    started = kitchen.voice("start", kitchen.mealie.link())  # far more than a pipe holds at once
    assert started.returncode == 0, started.stderr


def test_the_agent_is_handed_the_recipe_of_the_link(kitchen: Kitchen, monkeypatch: pytest.MonkeyPatch) -> None:  # AC 1
    given = kitchen.state.parent / "given"  # what a stand-in agent reads before it ends
    monkeypatch.setattr(models, "missing", list)
    monkeypatch.setattr(
        control, "SERVE", ["-c", f"import sys; open({str(given)!r}, 'wb').write(sys.stdin.buffer.read())"]
    )
    environ = {"VOICE_PORT": str(kitchen.port), "VOICE_STATE_DIR": str(kitchen.state)}
    assert control.start(environ, io.StringIO(), io.StringIO(), kitchen.mealie.link()) == 1  # it ended
    assert given.read_bytes() == handed_over(read(kitchen.mealie.link()))


def test_an_agent_that_never_takes_its_recipe_is_given_up(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    long = Recipe("Soup", (), ("Stir it. " * 100_000,))  # more than a pipe holds, so giving it has to wait
    monkeypatch.setattr(share, "read", lambda _link: long)
    monkeypatch.setattr(models, "missing", list)
    monkeypatch.setattr(control, "SERVE", ["-c", "import time; time.sleep(8)"])
    monkeypatch.setattr(control, "START_TIMEOUT_S", 0.5)
    out, err, began = io.StringIO(), io.StringIO(), time.monotonic()
    environ = {"VOICE_PORT": str(spare_port()), "VOICE_STATE_DIR": str(tmp_path)}
    assert control.start(environ, out, err, "a link") == 1
    assert time.monotonic() - began < 4
    assert "didn't start" in err.getvalue() and not (tmp_path / "agent.pid").exists()


@pytest.mark.parametrize("command", ["stop", "status", "serve"])
def test_only_start_takes_a_link(command: str, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as ended:
        main([command, "http://localhost/g/home/shared/r/" + SHARE_ID])
    assert ended.value.code == 2 and "only start" in capsys.readouterr().err


def test_a_recipe_is_handed_over_whole() -> None:  # AC 1
    with mealie_server() as mealie:
        recipe = read(mealie.link())
    for each in (recipe, SCRAMBLED_EGGS):
        taken = taken_over(io.BytesIO(handed_over(each)))
        assert taken == each and taken.id == each.id
    assert recipe.id == PORRIDGE["id"] and SCRAMBLED_EGGS.id is None


def test_the_agent_serves_the_recipe_it_was_handed(monkeypatch: pytest.MonkeyPatch) -> None:  # AC 1, AC 2
    served: list[Recipe] = []
    monkeypatch.setattr(web, "serve", lambda _port, recipe: served.append(recipe))
    soup = Recipe("Soup", (), ("Boil it.",))
    assert main(["serve"], environ={RECIPE_SETTING: "stdin"}, stdin=io.BytesIO(handed_over(soup))) == 0
    assert main(["serve"], environ={}, stdin=io.BytesIO(b"never read")) == 0
    assert served == [soup, SCRAMBLED_EGGS]


def test_an_agent_handed_nothing_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    # The start command ended before it gave the recipe.
    monkeypatch.setattr(web, "serve", lambda *_: pytest.fail("it serves with no recipe"))
    err = io.StringIO()
    assert main(["serve"], stderr=err, environ={RECIPE_SETTING: "stdin"}, stdin=io.BytesIO(b"")) == 2
    assert "recipe" in err.getvalue()


@pytest.mark.model
def test_the_recipe_is_spoken_with_mealie_stopped(kitchen: Kitchen) -> None:  # AC 1, AC 4
    link = kitchen.mealie.link()
    recipe = read(link)
    assert kitchen.voice("start", link).returncode == 0
    kitchen.mealie.shutdown()
    with page(kitchen.port) as ws:
        reply, _ = until(ws, "reply", timeout=60)
        assert reply["text"] == Session(recipe).start().text
