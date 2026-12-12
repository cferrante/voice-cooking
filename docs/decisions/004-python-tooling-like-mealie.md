# 004. Python tooling as Mealie runs it: uv, ruff, mypy and pytest

Date: 2026-12-12

## Status

Accepted

## Decision

uv, pinned in `mise.toml`, installs ruff, mypy and pytest as a locked development group in
`uv.lock`, at the versions and settings Mealie uses, and a `py:check` mise task runs them for
`make verify-fast`.

## Why

| Force | What it means here |
|---|---|
| [Decision 002](002-mealie-conventions-when-needed.md)'s trigger | The first Python code brings in Mealie's Python tooling |
| Mealie's own layout | `mise.toml` pins uv; `pyproject.toml` lists ruff, mypy and pytest in its `dev` group, locked in `uv.lock`; `mise run py:check` runs them (Mealie's `mealie-next` branch, read 2026-12-12) |
| Code that moves without reformatting | The same ruff rules (`B, C4, C90, DTZ, E, F, I, T, UP`, line length 120, Python 3.14, complexity 24) and pytest's "warnings are errors" setting |
| One lock for every Python tool | Versions and hashes in one file, installed with `uv sync --locked` |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Downloads | uv 0.13.13, 17.32 MB (GitHub, published 2026-12-04); ruff 0.17.6, 10.65 MB; mypy 2.4.1, 15.44 MB; pytest 9.2.0, 0.41 MB (PyPI wheels for Linux x86-64, read 2026-12-12). About 44 MB, plus small dependencies measured in step 001. 170 GB free |
| Time | A virtual environment (`.venv`) per clone, made by `make setup` |

## Options rejected

| Option | Why it lost |
|---|---|
| The standard library's `unittest`, no downloads | Free and enough for this code, but not what Mealie runs; tests would be rewritten if offered there |
| ruff as a binary pinned in `mise.toml` | One less step, but a second place a version lives; Mealie locks ruff in `uv.lock` |
| pip with a virtual environment | Needs another tool for hashed locks, and differs from Mealie |
| flake8, black and isort | Three tools for what ruff does, and not what Mealie runs |

## Revisit when

- Mealie changes its Python tools or their settings.
- A tool's version here falls behind Mealie's by a minor release.
