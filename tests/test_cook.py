"""./cook: what it lists and asks (step 007, AC 2, 3, 4 and 12), and what it installs, starts and
stops (AC 5, 6, 7, 11, 17 and 22). It runs in a copy of the repo with an empty home folder, and finds
no programs but the few named here. Stand-ins take the place of mise, uv, Python and the assistant:
they keep the same records of what is installed, and note each download. scripts/cook-install-check
does it all for real."""

import os
import pty
import re
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.tags import compatible_tags, cpython_tags, mac_platforms
from packaging.utils import parse_wheel_filename

from voice import models

REPO = Path(__file__).parent.parent
MAC = "Darwin arm64"
LINUX = "Linux x86_64"
QUESTION = "Download and install? [y/N]"
MAC_LIST = """\
To run the assistant, this computer needs:

  Speech models           211 MB   hear you (Whisper) and speak (Piper)
  Python packages         122 MB   run the speech models and the page
  mise                     60 MB   installs the other parts
  Python and uv            42 MB   run the assistant

  Total, about            435 MB   less if some of it is already installed

The speech models run on this computer: no account, no cost, and your voice stays here.
This repo is only about 1 MB.
The files go in the shared folders of mise and uv in your home folder, and in .venv here.
The README says how to remove them.
"""


MODELS = {tool for tool, _ in (*models.WHISPER_FILES, models.PIPER_VOICE, models.PIPER_VOICE_CONFIG)}
EVERYTHING = {"mise", "python", "uv", "packages", *MODELS}

# Each stand-in notes a download, unless the file `broken` names it: then it fails.
DOWNLOAD = """
download() {
  echo "$1" >>"$TEST/downloads"
  if [ -e "$TEST/broken" ] && [ "$(cat "$TEST/broken")" = "$1" ]; then echo "$1: checksum mismatch" >&2; exit 1; fi
}
pinned() { while read -r tool version; do if [ "$tool" = "$1" ]; then echo "$version"; fi; done <"$TEST/repo/pins"; }
"""
MISE = (
    DOWNLOAD
    + """
installs=$HOME/.local/share/mise/installs
case $1 in
  where) [ -e "$installs/$2/$(pinned "$2")" ] ;;
  which) [ -e "$installs/$2/$(pinned "$2")" ] && echo "$TEST/tools/$2" ;;
  install)
    shift
    for tool in "$@"; do
      case $tool in -*) continue ;; esac
      download "$tool"
      mkdir -p "$installs/$tool/$(pinned "$tool")"
    done
    ;;
esac
"""
)
# The repo's bin/mise: downloads itself first, to the place it is told.
BIN_MISE = (
    "".join(line for line in (REPO / "bin/mise").read_text().splitlines(True) if "MISE_VERSION:-" in line)
    .replace("local ", "")
    .splitlines()[0]
    + DOWNLOAD
    + """
if [ ! -x "$MISE_INSTALL_PATH" ]; then
  download mise
  mkdir -p "${MISE_INSTALL_PATH%/*}"
  cp "$TEST/tools/mise" "$MISE_INSTALL_PATH"
fi
exec "$MISE_INSTALL_PATH" "$@"
"""
)
UV = (
    DOWNLOAD
    + """
packages=$TEST/repo/.venv/packages
cached=$HOME/.cache/uv/packages
is_pinned() { [ -e "$1" ] && [ "$(cat "$1")" = "$(pinned packages)" ]; }
case " $* " in *" --check "*) is_pinned "$packages"; exit ;; esac
if ! is_pinned "$cached"; then
  case " $* " in *" --offline "*) exit 1 ;; esac
  download packages
  mkdir -p "${cached%/*}"
  pinned packages >"$cached"
fi
echo "$*" >"$TEST/synced"
mkdir -p "$TEST/repo/.venv/bin"
cp "$TEST/tools/assistant" "$TEST/repo/.venv/bin/python"
pinned packages >"$packages"
"""
)
ASSISTANT = """
case $* in
  *"voice status") [ -e "$TEST/running" ] && echo "voice: running at http://localhost:7890 (pid 1)" ;;
  *"voice start http://refused/") echo "voice: that link can't be used" >&2; exit 1 ;;
  *"voice start http"*)
    echo "$*" >>"$TEST/links"
    echo "voice: running at http://localhost:7890 (pid 1)"
    ;;
  *"voice start")
    if [ -e "$TEST/running" ]; then echo "voice: already running"; exit 1; fi
    if ! mise where http:piper-lessac-medium; then echo "voice: speech models aren't installed"; exit 1; fi
    echo started >>"$TEST/starts"
    : >"$TEST/running"
    echo "voice: serving http://localhost:7890 (pid 1)"
    ;;
  *"voice stop")
    if [ ! -e "$TEST/running" ]; then echo "voice: not running"; exit 0; fi
    rm "$TEST/running"
    echo "voice: stopped (pid 1)"
    ;;
esac
"""


@dataclass
class NewComputer:
    folder: Path

    def cook(self, *options: str, system: str = MAC, answer: str | None = None, **settings: str) -> tuple[int, str]:
        """Runs ./cook, in a terminal where `answer` is typed, or with no terminal."""
        env = {
            "HOME": str(self.folder / "home"),
            "PATH": str(self.folder / "bin"),
            "SYSTEM": system,
            "TEST": str(self.folder),
            **settings,
        }
        command = [str(self.folder / "repo" / "cook"), *options]
        if answer is None:
            ran = subprocess.run(
                command,
                env=env,
                cwd=self.folder,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=20,
                check=False,
            )
            return ran.returncode, ran.stdout
        ours, theirs = pty.openpty()
        os.write(ours, answer.encode())
        with subprocess.Popen(command, env=env, stdin=theirs, stdout=theirs, stderr=theirs) as running:
            os.close(theirs)
            shown = b"".join(_read(ours))
            os.close(ours)
            return running.wait(timeout=20), shown.decode().replace("\r\n", "\n")

    def add_program(self, name: str, does: str, folder: str = "bin") -> None:
        program = self.folder / folder / name
        program.parent.mkdir(parents=True, exist_ok=True)
        program.write_text(f"#!/bin/sh\n{does}\n")
        program.chmod(0o755)

    def pin(self, **versions: str) -> None:
        """The versions this copy of the repo asks for; "1" unless given."""
        tools = sorted(EVERYTHING - {"mise"})
        (self.folder / "repo" / "pins").write_text("".join(f"{t} {versions.get(t, '1')}\n" for t in tools))

    def fix_mise(self, version: str) -> None:
        """Changes the version of mise that this copy of the repo fixes."""
        script = self.folder / "repo/bin/mise"
        script.write_text(re.sub(r"(MISE_VERSION:-)[\d.]+", rf"\g<1>{version}", script.read_text()))

    def break_download(self, tool: str) -> None:
        (self.folder / "broken").write_text(tool)

    def repair(self) -> None:
        (self.folder / "broken").unlink()

    def downloads(self) -> list[str]:
        """What was downloaded since this was last asked, in order."""
        noted = self.folder / "downloads"
        if not noted.exists():
            return []
        names = noted.read_text().split()
        noted.unlink()
        return names

    def starts(self) -> int:
        noted = self.folder / "starts"
        return len(noted.read_text().splitlines()) if noted.exists() else 0

    def running(self) -> bool:
        return (self.folder / "running").exists()

    def untouched(self) -> bool:
        """Nothing was downloaded, and the home folder is still empty."""
        return not self.downloads() and not list((self.folder / "home").iterdir())

    def make_setup(self) -> None:
        """What `make setup` leaves, run with a mise that the person installed."""
        self.add_program("mise", MISE)
        env = {
            "HOME": str(self.folder / "home"),
            "PATH": str(self.folder / "bin"),
            "TEST": str(self.folder),
        }
        for command in (
            ["bin/mise", "install", "--locked", *sorted(EVERYTHING - {"mise", "packages"})],
            ["tools/uv", "sync", "--locked"],
        ):
            subprocess.run([self.folder / command[0], *command[1:]], env=env, check=True)
        self.downloads()


def _read(terminal: int) -> Iterator[bytes]:
    while True:
        try:
            part = os.read(terminal, 4096)
        except OSError:  # how Linux says that the other side has closed
            return
        if not part:  # how macOS says it
            return
        yield part


@pytest.fixture
def computer(tmp_path: Path) -> NewComputer:
    new = NewComputer(tmp_path)
    for folder in ("home", "bin", "repo"):
        (tmp_path / folder).mkdir()
    shutil.copy(REPO / "cook", tmp_path / "repo" / "cook")
    new.pin()
    new.add_program("mise", BIN_MISE, "repo/bin")
    for name, does in {"mise": MISE, "uv": UV, "assistant": ASSISTANT}.items():
        new.add_program(name, does, "tools")
    new.add_program(
        "uname",
        'set -- $SYSTEM "$1"; case $3 in -s) echo "$1" ;; -m) echo "$2" ;; *) echo "$1 $2" ;; esac',
    )
    # What ./cook may use, being on every system, and what only the stand-ins use.
    for name in ("bash", "dirname", "ps", "sed", "sleep", "sort", "cat", "cp", "mkdir", "rm"):
        found = shutil.which(name)
        assert found
        (tmp_path / "bin" / name).symlink_to(found)
    return new


def sizes(shown: str) -> dict[str, int]:
    return {name: int(size) for name, size in re.findall(r"^  (\S.*?) +(\d+) MB  ", shown, re.MULTILINE)}


def test_it_lists_what_it_needs_then_asks(computer: NewComputer) -> None:
    _, shown = computer.cook(answer="n\n")
    assert MAC_LIST in shown
    assert shown.index(MAC_LIST) < shown.index(QUESTION)


@pytest.mark.parametrize("system", [MAC, LINUX])
def test_the_parts_go_from_largest_to_smallest_and_add_up(computer: NewComputer, system: str) -> None:
    _, shown = computer.cook(system=system)
    *parts, total = sizes(shown).values()
    assert len(parts) == 4
    assert parts == sorted(parts, reverse=True)
    assert sum(parts) == total


def test_on_linux_mise_is_smaller_where_zstd_can_unpack_it(computer: NewComputer) -> None:
    _, without = computer.cook(system=LINUX)
    computer.add_program("zstd", "exit 0")
    _, with_zstd = computer.cook(system=LINUX)
    assert (sizes(without)["mise"], sizes(with_zstd)["mise"]) == (79, 57)


@pytest.mark.parametrize("answer", ["n\n", "\n", "no\n", "maybe\n", "\x04"])
def test_any_answer_but_yes_downloads_nothing(computer: NewComputer, answer: str) -> None:
    code, shown = computer.cook(answer=answer)
    assert QUESTION in shown
    assert shown.endswith("Nothing was downloaded.\n")  # and does no more
    assert code == 1
    assert computer.untouched()


@pytest.mark.parametrize("answer", ["y\n", "Y\n", "yes\n"])
def test_yes_goes_on(computer: NewComputer, answer: str) -> None:
    code, shown = computer.cook(answer=answer)
    assert QUESTION in shown
    assert code == 0
    assert computer.running()


def test_with_no_terminal_it_names_the_option_that_answers_yes(computer: NewComputer) -> None:
    code, shown = computer.cook()
    assert MAC_LIST in shown
    assert shown.endswith("To install without being asked: ./cook --yes\n")  # and does no more
    assert QUESTION not in shown
    assert code == 1
    assert computer.untouched()


def test_the_yes_option_goes_on_without_asking(computer: NewComputer) -> None:
    code, shown = computer.cook("--yes")
    assert MAC_LIST in shown
    assert QUESTION not in shown
    assert code == 0
    assert computer.running()


@pytest.mark.parametrize("system", ["Darwin x86_64", "Linux aarch64", "FreeBSD amd64"])
def test_another_system_is_refused(computer: NewComputer, system: str) -> None:
    code, shown = computer.cook("--yes", system=system)
    assert "a Mac with an Apple chip" in shown
    assert "Linux on a 64-bit Intel or AMD processor" in shown
    assert "MB" not in shown
    assert code == 1
    assert computer.untouched()


def test_an_unknown_option_is_refused(computer: NewComputer) -> None:
    code, shown = computer.cook("--yess")
    assert "Usage: ./cook" in shown
    assert code == 2
    assert computer.untouched()


@pytest.mark.parametrize("system", [MAC, LINUX])
def test_the_python_packages_are_the_size_the_lock_file_gives(computer: NewComputer, system: str) -> None:
    _, shown = computer.cook(system=system)
    assert sizes(shown).get("Python packages") == pytest.approx(locked_megabytes(system), rel=0.1)


def test_it_installs_what_a_session_needs_and_starts(computer: NewComputer) -> None:
    code, shown = computer.cook("--yes")
    downloaded = computer.downloads()
    assert set(downloaded) == EVERYTHING
    assert len(downloaded) == len(EVERYTHING)
    assert "voice: serving http://localhost:7890" in shown
    assert "not running" not in shown
    assert "Chrome or Edge" in shown
    assert "./cook stop" in shown
    assert code == 0
    assert computer.starts() == 1


def test_the_developers_packages_are_neither_added_nor_removed(computer: NewComputer) -> None:
    computer.cook("--yes")
    options = (computer.folder / "synced").read_text().split()
    assert {"--locked", "--no-dev", "--inexact"} <= set(options)


@pytest.mark.parametrize("before", ["cook", "make setup"])
def test_with_everything_installed_it_only_starts(computer: NewComputer, before: str) -> None:
    if before == "cook":
        computer.cook("--yes")
        computer.cook("stop")
    else:
        computer.make_setup()
    computer.downloads()
    code, shown = computer.cook()
    assert "MB" not in shown
    assert "http://localhost:7890" in shown
    assert code == 0
    assert computer.running()
    assert computer.downloads() == []


def test_a_running_assistant_is_left_as_it_is(computer: NewComputer) -> None:
    computer.cook("--yes")
    code, shown = computer.cook()
    assert "http://localhost:7890" in shown
    assert "./cook stop" in shown
    assert code == 0
    assert computer.starts() == 1


@pytest.mark.parametrize("options", [["http://a b/"], ["--yes", "http://a b/"], ["http://a b/", "--yes"]])
def test_a_link_is_passed_on_as_it_is(computer: NewComputer, options: list[str]) -> None:  # step 008, AC 1
    computer.cook("--yes")  # one that runs already: the start command decides if the recipe is the same
    code, shown = computer.cook(*options)
    assert code == 0 and "http://localhost:7890" in shown and "press Start" in shown
    assert (computer.folder / "links").read_text() == "-B -m voice start http://a b/\n"


def test_a_link_that_cant_be_used_ends_with_its_message(computer: NewComputer) -> None:  # step 008, AC 20, AC 21
    computer.cook("--yes")
    code, shown = computer.cook("http://refused/")
    assert code != 0
    assert "that link can't be used" in shown and "press Start" not in shown


def test_the_link_is_used_only_after_the_install(computer: NewComputer) -> None:  # step 008, AC 1
    code, shown = computer.cook("http://a/")
    assert code == 1 and computer.untouched() and not (computer.folder / "links").exists()
    code, _ = computer.cook("--yes", "http://a/")
    assert code == 0 and (computer.folder / "links").exists()


@pytest.mark.parametrize(
    "options", [["http://a/", "http://b/"], ["stop", "http://a/"], ["http://a/", "stop"], ["--yes", "stop"], ["-x"]]
)
def test_options_that_dont_go_together_are_refused(computer: NewComputer, options: list[str]) -> None:
    code, shown = computer.cook(*options)
    assert code == 2 and "Usage: ./cook" in shown
    assert computer.untouched()


def test_an_empty_link_isnt_taken_for_no_link(computer: NewComputer) -> None:  # step 008, AC 20
    computer.cook("--yes")
    computer.cook("stop")
    before = computer.starts()
    computer.cook("")
    assert computer.starts() == before


def test_stop_twice_changes_nothing_the_second_time(computer: NewComputer) -> None:
    computer.cook("--yes")
    assert computer.cook("stop") == (0, "voice: stopped (pid 1)\n")
    assert not computer.running()
    assert computer.cook("stop") == (0, "voice: not running\n")


def test_stop_works_when_the_packages_folder_is_gone(computer: NewComputer) -> None:
    agent = computer.folder / "repo" / "agent"
    agent.write_text("import time\ntime.sleep(60)\n")
    with subprocess.Popen([sys.executable, str(agent), "-m", "voice", "serve"]) as running:
        state = computer.folder / "repo/.voice"
        state.mkdir()
        (state / "agent.pid").write_text(f"{running.pid}\n")
        try:
            assert computer.cook("stop") == (0, f"voice: stopped (pid {running.pid})\n")
            assert running.wait(timeout=5) != 0
        finally:
            running.kill()


def test_without_the_packages_folder_stop_leaves_another_program_alone(computer: NewComputer) -> None:
    with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]) as another:
        state = computer.folder / "repo/.voice"
        state.mkdir()
        (state / "agent.pid").write_text(f"{another.pid}\n")
        try:
            assert computer.cook("stop") == (0, "voice: not running\n")
            assert another.poll() is None
        finally:
            another.kill()


def test_stop_before_anything_is_installed(computer: NewComputer) -> None:
    assert computer.cook("stop") == (0, "voice: not running\n")
    assert computer.untouched()


@pytest.mark.parametrize(
    ("broken", "step"),
    [
        ("mise", "mise"),
        ("python", "the tools and speech models"),
        ("http:piper-lessac-medium", "the tools and speech models"),
        ("packages", "the Python packages"),
    ],
)
def test_a_failed_download_starts_nothing_then_completes(computer: NewComputer, broken: str, step: str) -> None:
    computer.break_download(broken)
    code, shown = computer.cook("--yes")
    assert f"{broken}: checksum mismatch" in shown
    assert f"Installing {step} failed" in shown  # and not a later step, tried without it
    assert "Nothing was started" in shown
    assert "./cook" in shown.splitlines()[-1]
    assert code == 1
    assert computer.starts() == 0
    had = set(computer.downloads()) - {broken}
    computer.repair()
    code, _ = computer.cook("--yes")
    assert code == 0
    assert computer.running()
    assert set(computer.downloads()) == EVERYTHING - had


@pytest.mark.parametrize(
    ("changed", "listed"),
    [
        ("http:whisper-base-en-model", {"Speech model": 148}),
        ("http:piper-lessac-medium-config", {"Speech model": 63}),
        ("packages", {"Python packages": 122}),
        ("uv", {"uv": 15}),
        ("python", {"Python": 27}),
    ],
)
def test_after_a_changed_pin_only_that_part_is_listed_and_installed(
    computer: NewComputer, changed: str, listed: dict[str, int]
) -> None:
    computer.cook("--yes")
    computer.downloads()
    computer.pin(**{changed: "2"})
    code, shown = computer.cook()
    assert sizes(shown) == {**listed, "Total, about": sum(listed.values())}
    assert code == 1
    assert computer.downloads() == []
    code, _ = computer.cook("--yes")
    assert code == 0
    assert computer.downloads() == [changed]
    assert computer.starts() == 2  # it was running the old version


def test_a_new_version_of_mise_alone_is_the_only_part_listed(computer: NewComputer) -> None:
    computer.cook("--yes")
    computer.downloads()
    computer.fix_mise("2099.1.1")
    code, shown = computer.cook()
    assert sizes(shown) == {"mise": 60, "Total, about": 60}
    assert code == 1
    code, _ = computer.cook("--yes")
    assert code == 0
    assert computer.downloads() == ["mise"]
    assert (computer.folder / "home/.local/share/mise/bootstrap/mise-2099.1.1").exists()
    code, shown = computer.cook()
    assert (code, computer.downloads()) == (0, [])


def test_packages_that_changed_with_uv_are_listed_before_their_download(computer: NewComputer) -> None:
    computer.cook("--yes")
    computer.downloads()
    computer.pin(uv="2", packages="2")
    code, shown = computer.cook(answer="y\nn\n")
    assert "uv                       15 MB" in shown
    assert "Python packages         122 MB" in shown
    assert shown.count(QUESTION) == 2
    assert shown.endswith("The rest was not downloaded, and nothing was started.\n")
    assert code == 1
    assert computer.downloads() == ["uv"]
    code, _ = computer.cook("--yes")
    assert code == 0
    assert computer.downloads() == ["packages"]


def test_a_tilde_in_mises_folder_is_the_home_folder(computer: NewComputer) -> None:
    code, _ = computer.cook("--yes", MISE_DATA_DIR="~/tools")
    assert code == 0
    assert list((computer.folder / "home/tools/bootstrap").iterdir())
    assert not (computer.folder / "repo/~").exists()


def test_another_mise_is_left_alone_and_the_repos_own_installs(computer: NewComputer) -> None:
    computer.add_program("mise", 'echo "$*" >>"$TEST/other"; exit 1')
    before = (computer.folder / "bin" / "mise").read_text()
    code, _ = computer.cook("--yes", MISE_VERSION="2020.1.1", MISE_INSTALL_PATH="/elsewhere")
    assert code == 0
    own = computer.folder / "home/.local/share/mise/bootstrap"
    pinned = re.search(r"MISE_VERSION:-([\d.]+)", (REPO / "bin/mise").read_text())
    assert pinned
    assert [file.name for file in own.iterdir()] == [f"mise-{pinned[1]}"]
    assert (computer.folder / "bin" / "mise").read_text() == before
    asked = computer.folder / "other"
    assert not asked.exists() or "install" not in asked.read_text()


def locked_megabytes(system: str) -> float:
    """What uv downloads to run the assistant: for each package, the file that suits the system best."""
    kernel, processor = system.split()
    platforms = (
        list(mac_platforms((15, 0), processor))
        if kernel == "Darwin"
        else [f"manylinux_2_{minor}_x86_64" for minor in range(39, 4, -1)] + ["manylinux2014_x86_64"]
    )
    tags = [*cpython_tags((3, 14), platforms=platforms), *compatible_tags((3, 14), "cp314", platforms)]
    best_first = {tag: place for place, tag in reversed(list(enumerate(tags)))}
    marks = {
        "sys_platform": kernel.lower(),
        "platform_system": kernel,
        "platform_machine": processor,
        "python_version": "3.14",
        "python_full_version": "3.14.0",
    }
    export = ["uv", "export", "--quiet", "--locked", "--no-dev", "--no-hashes", "--no-emit-project"]
    listed = subprocess.run(export, cwd=REPO, capture_output=True, text=True, check=True).stdout
    needed = [Requirement(line) for line in listed.splitlines() if line and not line.startswith((" ", "#"))]
    locked = {
        (package["name"], f"=={package['version']}"): package
        for package in tomllib.loads((REPO / "uv.lock").read_text())["package"]
    }
    total = 0
    for package in needed:
        if package.marker and not package.marker.evaluate(marks):
            continue
        files = locked[package.name, str(package.specifier)]
        suited = [
            (min(best_first[tag] for tag in fits), wheel["size"])
            for wheel in files.get("wheels", [])
            if (fits := parse_wheel_filename(wheel["url"].rsplit("/", 1)[1])[3] & best_first.keys())
        ]
        total += min(suited)[1] if suited else files["sdist"]["size"]
    return total / 1e6
