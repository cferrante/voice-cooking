"""Run-time dependencies and their boundaries: the voice packages are installed, the session core
uses none of them, and each outside voice library is imported by its adapter module only
(AC 13 of step 002; decisions 006, 016 and 017)."""

import ast
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CORE = ROOT / "cooking"
# Where the repo's own Python lives; tests are held to the boundaries too.
OWN_CODE = ("cooking", "mealie", "measure", "voice", "tests")

# Each outside library the agent uses, by the module it is imported as, and the one module
# allowed to import it (decisions 017 and 018).
ADAPTER_OF = {
    "fastapi": "voice/web.py",
    "uvicorn": "voice/web.py",
    "pipecat": "voice/pipeline.py",
    "faster_whisper": "voice/stt_whisper.py",
    "piper_tts": "voice/tts_piper.py",
}

# Modules a library has retired, each with its replacement; a retired module's submodules are
# retired too. Each warns now and is gone in the library's 2.0: Piper 1.9 renamed `piper` to
# `piper_tts`; Pipecat 1.3 replaced `PipelineTask` and `PipelineRunner` with `PipelineWorker`
# and `WorkerRunner`, in new modules.
RETIRED = {
    "piper": "piper_tts",
    "pipecat.pipeline.task": "pipecat.pipeline.worker",
    "pipecat.pipeline.runner": "pipecat.workers.runner",
}


@pytest.mark.parametrize("module", sorted(ADAPTER_OF))
def test_voice_package_is_installed(module: str) -> None:  # AC 11
    # find_spec locates a package without importing it, so this loads no model and stays fast.
    assert importlib.util.find_spec(module) is not None, f"{module} isn't installed: run uv sync"


def imported_paths(source: str) -> set[str]:
    """The full dotted name of every module a file imports; relative imports are left out. For
    `from a.b import c`, both `a.b` and `a.b.c`, since `c` may be a module."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def imported_modules(source: str) -> set[str]:
    """The top-level names of every module a file imports; relative imports are left out."""
    return {name.split(".")[0] for name in imported_paths(source)}


def own_files() -> list[Path]:
    return sorted(p for d in OWN_CODE if (ROOT / d).is_dir() for p in (ROOT / d).rglob("*.py"))


def test_core_imports_only_the_standard_library() -> None:  # AC 13, decision 006
    outside = {
        f"{path.name}: {name}"
        for path in sorted(CORE.glob("*.py"))
        for name in imported_modules(path.read_text())
        if name not in sys.stdlib_module_names
        and name != "cooking"
        and not (name == "mealie" and path.name == "__main__.py")  # the edge reads the recipe, not the core
    }
    assert not outside, f"the session core imports outside the standard library: {sorted(outside)}"


def test_reading_mealie_needs_no_package() -> None:  # step 008, decision 035
    files = sorted((ROOT / "mealie").glob("*.py"))
    assert files
    outside = {
        f"{path.name}: {name}"
        for path in files
        for name in imported_modules(path.read_text())
        if name not in sys.stdlib_module_names and name not in ("cooking", "mealie")
    }
    assert not outside, f"mealie/ imports outside the standard library: {sorted(outside)}"


def test_each_voice_library_is_imported_by_its_adapter_only() -> None:  # AC 13
    strays = {
        f"{path.relative_to(ROOT)} imports {name}"
        for path in own_files()
        for name in imported_modules(path.read_text())
        if name in ADAPTER_OF and path.relative_to(ROOT).as_posix() != ADAPTER_OF[name]
    }
    assert not strays, f"a voice library imported outside its adapter: {sorted(strays)}"


def retired(module: str) -> str | None:
    """The retired module that `module` is or lies under, if any."""
    return next((old for old in RETIRED if module == old or module.startswith(old + ".")), None)


def test_no_retired_import_name_is_used() -> None:  # AC 13
    retired_imports = {
        f"{path.relative_to(ROOT)} imports {name}, now {RETIRED[old]}"
        for path in own_files()
        for name in imported_paths(path.read_text())
        if (old := retired(name))
    }
    assert not retired_imports, f"a retired import name: {sorted(retired_imports)}"


def test_the_import_check_sees_a_third_party_import() -> None:  # AC 13
    assert imported_modules("import numpy\nfrom pipecat.audio import vad\nfrom . import session\n") == {
        "numpy",
        "pipecat",
    }


def test_the_retired_check_sees_a_retired_submodule() -> None:  # AC 13
    source = "import piper\nfrom pipecat.pipeline.task import PipelineTask\nfrom pipecat.pipeline import runner\n"
    assert {old for name in imported_paths(source) if (old := retired(name))} == set(RETIRED)
    assert retired("pipecat.pipeline.worker") is None and retired("piper_tts") is None
