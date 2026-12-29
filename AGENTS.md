# Repository guide

A hands-free voice cooking assistant that guides a cook through a Mealie recipe, answering only from the recipe.

How work is done here: [CONTRIBUTING.md](CONTRIBUTING.md).

## Commands

- `./cook ["<link>"]`: installs what a session needs, after asking, and starts the voice agent, on a
  recipe shared in Mealie or, with no link, the built-in one; run again, it
  installs only what is missing or has changed. `./cook stop` stops it. `./cook --yes` doesn't ask.
- `python3 -B -m cooking [--log PATH] [--recipe LINK]`: a session in text mode, on a recipe shared
  in Mealie or, with no link, the built-in one; the
  turn log goes to `--log`, else `TURN_LOG`, else `./turns.jsonl`.
- `uv run --locked python -B -m voice start ["<link>"]|status|stop`: the voice agent in the background,
  on `VOICE_PORT` (default 7890); its log is `.voice/agent.log`. `serve` is internal: `start`
  runs it.
- `uv run --locked python -B -m measure scripted [--spoken]`: a fixed conversation with known right answers,
  typed or in a synthetic voice; prints a row for `docs/results.md`, and what was missed.
- `uv run --locked python -B -m measure recipes [--faults] ["<link>"...]`: what the assistant makes of recipes shared
  in Mealie, in counts. With no link, it reads them from standard input, which keeps them out of the shell's history.
- `make setup`: once per clone; needs mise. Installs the tools `mise.toml` pins, from
  `mise.lock` (a tool change: edit `mise.toml`, run
  `mise lock --platform linux-x64,macos-arm64`, commit both). On a Mac, and to update mise
  itself: [CONTRIBUTING.md](CONTRIBUTING.md#getting-started).
- `make verify-fast`: lint and the repo's own shell tests, `TEST_JOBS` at once (default one
  per core). Run it before each commit; it must pass.
- `make py-check`: the Python check, part of `verify-fast` through `repo.mk`: runs
  `mise run py:check` (ruff format and lint, mypy, and pytest without the `model` tests).
- Python tools: a change to `pyproject.toml`'s `dev` group needs `uv lock`; commit both.
  `make setup` makes `.venv` from `uv.lock`.
- `make verify`: adds the full-history secret scan, workflow lint and audit (zizmor), and the tests marked
  `model`, which load a speech model (`mise run py:test-models`), and a full `./cook` install in an
  empty home folder, which downloads about 500 MB each time. CI runs it; run it before a pull request.
- This repo's own targets go in `repo.mk` (`REPO_CHECKS += <target>` adds one to
  `verify-fast`, `REPO_SHELL_FILES += <path>` lints another script); the `Makefile` holds
  only the common targets and isn't edited.

## Where things are

- `docs/roadmap.md`: milestones, every step and its status, and at most two next steps.
- `docs/results.md`: the targets, and what each run measured against them.
- `docs/steps/`: a folder per step: its spec, approved before any code, and its
  plan with checks, deviations and review outcomes.
- `docs/decisions/`: one record per decision, never renumbered.
- `docs/using.md`: every command form, how voice behaves, settings; `docs/turn-log.md`: the log's fields;
  `docs/spoken-amounts.md`: how each kind of amount is spoken, which a test compares with the program.
- `docs/glossary.md`: the terms the specs and records use, each with a heading to link to.
- `CHANGELOG.md`: what changed for someone running the assistant, by version.
- `.claude/rules/`: rules for some files only, each with a `paths:` header (`python.md`).

## Invariants

| Rule | How it is checked |
|---|---|
| Every step moves the current milestone's outcome; a tooling-only step names the step that needs it | Branch review compares the step's outcome with its milestone row |
| A Mealie convention arrives only in the step that [decision 002](docs/decisions/002-mealie-conventions-when-needed.md) names as its trigger, or by a record that changes the trigger | Branch review compares the diff with decision 002's table and notes |
| Existing code changes step by step; a restart needs its own decision record | Branch review flags a rewrite with no record |
| Every tool a step adds is installed by `make setup`. `./cook` installs only a part of it, from the same lock files; no step adds another setup command | Branch review checks the diff's new tools against the `setup` target, and against `./cook` if a session needs them |
| README "Status" says what is built, in progress and planned | Branch review compares it with the roadmap; each step's closing commit updates it |

## Gotchas

- Text mode ends with a `BrokenPipeError` traceback when its output is closed early
  (`python3 -B -m cooking | head -1`). Read the whole output, or the turn log, instead.
- Start Python by hand with `-B` (`python3 -B`, `uv run --locked python -B`): otherwise it
  writes `__pycache__` into the source folders, and a stale copy can mislead a break test.
