# 004. Python tooling as Mealie runs it: uv, ruff, mypy and pytest

Date: 2026-12-12

## Status

Accepted

## Decision

Python and uv, pinned in `mise.toml`, run ruff, mypy and pytest from a locked development group
in `uv.lock`, at the versions and settings Mealie uses, and a `py:check` mise task runs them for
`make verify-fast`.

## Why

| Driver | What it means for this decision |
|---|---|
| [Decision 002](002-mealie-conventions-when-needed.md)'s trigger | The first Python code brings in Mealie's Python tooling |
| Mealie's own layout | `mise.toml` pins Python and uv; `pyproject.toml` lists ruff, mypy and pytest in its `dev` group, locked in `uv.lock`; `mise run py:check` runs them (Mealie's `mealie-next` branch, read 2026-12-12) |
| Code that moves without reformatting | The same ruff rules (`B, C4, C90, DTZ, E, F, I, T, UP`, line length 120, Python 3.14, complexity 24) and pytest's "warnings are errors" setting |
| One lock for every Python tool | Versions and hashes in one file; `uv run --locked` makes `.venv` from it on first use and never re-resolves |
| One Python, never downloaded by uv | mise installs the pinned Python at `make setup`; `UV_PYTHON` and `UV_PYTHON_DOWNLOADS=never` in `mise.toml` make uv use exactly that one |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Downloads | Python 3.14.10, 36.87 MB (python-build-standalone 20261201, checksum in `mise.lock`, read 2026-12-12); uv 0.13.13, 17.32 MB (GitHub, published 2026-12-04); ruff 0.17.6, 10.65 MB; mypy 2.4.1, 15.44 MB; pytest 9.2.0, 0.41 MB (PyPI wheels for Linux x86-64, read 2026-12-12). About 81 MB, plus small dependencies measured in step 001 |
| Time | A virtual environment (`.venv`, about 90 MB) per clone, made by the first `uv run`, which `make verify-fast` runs |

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
