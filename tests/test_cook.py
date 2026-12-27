"""./cook before it installs anything: which systems it runs on, what it lists and what it asks
(step 007, AC 2, 3, 4 and 12). It runs as on a new computer: an empty home folder, and no programs but
bash and stand-ins for `uname` and for the two that could download."""

import os
import pty
import re
import shutil
import subprocess
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.tags import compatible_tags, cpython_tags, mac_platforms
from packaging.utils import parse_wheel_filename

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


@dataclass
class NewComputer:
    folder: Path

    def cook(self, *options: str, system: str = MAC, answer: str | None = None) -> tuple[int, str]:
        """Runs ./cook, in a terminal where `answer` is typed, or with no terminal."""
        env = {
            "HOME": str(self.folder / "home"),
            "PATH": str(self.folder / "bin"),
            "SYSTEM": system,
            "DOWNLOADS": str(self.folder / "downloads"),
        }
        command = [str(REPO / "cook"), *options]
        if answer is None:
            ran = subprocess.run(
                command,
                env=env,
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

    def add_program(self, name: str, does: str) -> None:
        program = self.folder / "bin" / name
        program.write_text(f"#!/bin/sh\n{does}\n")
        program.chmod(0o755)

    def untouched(self) -> bool:
        """Nothing asked for a download, and the home folder is still empty."""
        return not (self.folder / "downloads").exists() and not list((self.folder / "home").iterdir())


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
    (tmp_path / "home").mkdir()
    (tmp_path / "bin").mkdir()
    stand_ins = {
        "uname": 'set -- $SYSTEM "$1"; case $3 in -s) echo "$1" ;; -m) echo "$2" ;; *) echo "$1 $2" ;; esac',
        "curl": 'echo curl >>"$DOWNLOADS"; exit 1',
        "wget": 'echo wget >>"$DOWNLOADS"; exit 1',
    }
    new = NewComputer(tmp_path)
    for name, does in stand_ins.items():
        new.add_program(name, does)
    bash = shutil.which("bash")
    assert bash
    (tmp_path / "bin" / "bash").symlink_to(bash)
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
    _, shown = computer.cook(answer=answer)
    assert QUESTION in shown
    assert "Nothing was downloaded." not in shown


def test_with_no_terminal_it_names_the_option_that_answers_yes(computer: NewComputer) -> None:
    code, shown = computer.cook()
    assert MAC_LIST in shown
    assert shown.endswith("To install without being asked: ./cook --yes\n")  # and does no more
    assert QUESTION not in shown
    assert code == 1
    assert computer.untouched()


def test_the_yes_option_goes_on_without_asking(computer: NewComputer) -> None:
    _, shown = computer.cook("--yes")
    assert MAC_LIST in shown
    assert QUESTION not in shown
    assert "Nothing was downloaded." not in shown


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
