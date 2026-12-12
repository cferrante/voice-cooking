---
paths:
  - "**/*.py"
---

# Python

`make verify-fast` runs ruff, mypy and pytest with Mealie's settings (decision 004); these are
the rules those tools can't check.

- The standard library only at run time, until a decision record adds a dependency.
- The session core (`cooking/` apart from `__main__.py`) reads no input, writes no output,
  opens no files and reads no clock (decision 006). The edges take them as arguments.
- Answers about quantities and steps come only from the recipe. When the recipe doesn't say,
  the reply says so; nothing is inferred or guessed (decision 005).
- Tests are pytest functions with plain `assert`, need no network or microphone, and each one
  names the acceptance criterion it covers (`# AC 6`).
