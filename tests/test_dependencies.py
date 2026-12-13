"""Run-time dependencies and their boundaries: the voice packages are installed, the session core
uses none of them, and each outside voice library is imported by its adapter module only
(step 002, row 002.2, AC 13; decisions 006, 016 and 017)."""

import ast
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CORE = ROOT / "cooking"
# Where the repo's own Python lives; tests are held to the boundaries too.
OWN_CODE = ("cooking", "voice", "tests")

# Each outside library the agent uses, by the module it is imported as, and the one module
# allowed to import it (decisions 017 and 018).
ADAPTER_OF = {
    "fastapi": "voice/web.py",
    "uvicorn": "voice/web.py",
    "pipecat": "voice/pipeline.py",
    "faster_whisper": "voice/stt_whisper.py",
    "piper_tts": "voice/tts_piper.py",
}

# Import names a library has retired: Piper 1.9 renamed `piper` to `piper_tts`, and `import piper`
# warns now and stops working in Piper 2.0.
RETIRED = {
    "piper": "piper_tts",
}


@pytest.mark.parametrize("module", sorted(ADAPTER_OF))
def test_voice_package_is_installed(module: str) -> None:
    # find_spec locates a package without importing it, so this loads no model and stays fast.
    assert importlib.util.find_spec(module) is not None, f"{module} isn't installed: run uv sync"


def imported_modules(source: str) -> set[str]:
    """The top-level names of every module a file imports; relative imports are left out."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


def own_files() -> list[Path]:
    return sorted(p for d in OWN_CODE if (ROOT / d).is_dir() for p in (ROOT / d).rglob("*.py"))


def test_core_imports_only_the_standard_library() -> None:
    outside = {
        f"{path.name}: {name}"
        for path in sorted(CORE.glob("*.py"))
        for name in imported_modules(path.read_text())
        if name not in sys.stdlib_module_names and name != "cooking"
    }
    assert not outside, f"the session core imports outside the standard library: {sorted(outside)}"


def test_each_voice_library_is_imported_by_its_adapter_only() -> None:  # AC 13
    strays = {
        f"{path.relative_to(ROOT)} imports {name}"
        for path in own_files()
        for name in imported_modules(path.read_text())
        if name in ADAPTER_OF and path.relative_to(ROOT).as_posix() != ADAPTER_OF[name]
    }
    assert not strays, f"a voice library imported outside its adapter: {sorted(strays)}"


def test_no_retired_import_name_is_used() -> None:  # AC 13
    retired = {
        f"{path.relative_to(ROOT)} imports {name}, now {RETIRED[name]}"
        for path in own_files()
        for name in imported_modules(path.read_text())
        if name in RETIRED
    }
    assert not retired, f"a retired import name: {sorted(retired)}"


def test_the_import_check_sees_a_third_party_import() -> None:
    assert imported_modules("import numpy\nfrom pipecat.audio import vad\nfrom . import session\n") == {
        "numpy",
        "pipecat",
    }
