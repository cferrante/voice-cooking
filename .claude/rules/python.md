---
paths:
  - "**/*.py"
---

# Python

`make verify-fast` runs ruff, mypy and pytest with Mealie's settings (decision 004); these are
the rules those tools can't check.

- The session core (`cooking/`) uses the standard library only. The voice agent (`voice/`) may
  use the run-time dependencies in `pyproject.toml`, each added by a decision record; each
  outside voice library is imported only by its adapter module (decision 017).
  `tests/test_dependencies.py` checks both.
- The session core (`cooking/` apart from `__main__.py`) reads no input, writes no output,
  opens no files and reads no clock (decision 006). The edges take them as arguments.
- Answers about quantities and steps come only from the recipe. With no answer there,
  the reply says only what is known, and nothing is inferred or guessed (decisions 005 and 028).
- Tests are pytest functions with plain `assert`, need no network or microphone, and each one
  names the acceptance criterion it covers (`# AC 6`).
