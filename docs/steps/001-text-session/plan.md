# Step 001: cooking session in text mode, plan

Milestone: M1 · Step: 001 · Status: Done

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done.

## Approach

| Part | How |
|---|---|
| Layout | Package `cooking/` (`recipe.py`, `session.py`, `commands.py`, `turnlog.py`, `__main__.py`), run as `python3 -m cooking`; tests in `tests/`, pytest style |
| Core with no I/O | `Session` holds the step and returns a `Reply` (action, text, and the recipe line it quotes); `respond(session, said)` is the only path from words to a change. No input, output, files or clock in the core, so text and voice sit in front of the same code |
| Edges injected | `main()` takes its arguments, input, output, error stream and environment, so tests drive a whole session without a subprocess; one end-to-end test runs the real command |
| Matching | A fixed phrase table and one "how much" pattern; an ingredient matches by its name, its plural or an exact alias ("pepper" for "black pepper"), never by closest match |
| Test-first | Each row's tests are written first and seen failing because the module is missing, then the code; then one break per row proves a test catches it |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| Compiled `__pycache__` files committed with code carry the absolute source path into history | 001.1: `.gitignore` has `__pycache__/`, `.venv/` and `turns.jsonl` before the first `.py` file |
| A break restored within the same second, at the same size, runs stale cached bytecode, so a correct tree reads red | 001.1: tests run with `PYTHONDONTWRITEBYTECODE=1` and no pytest cache |
| A check that reads every file on disk, not only tracked ones, also reads the third-party files under `.venv` | 001.1: `.venv` is git-ignored, and `make verify-fast` must pass with it present |
| "how much do I need?" read as an ingredient called "do i need" | 001.3: a test for "how much" with no name |
| A time with no offset passes a loose format check | 001.4: the AC 10 test requires an RFC 3339 offset |
| A turn-log write failing mid-session crashes with a traceback | 001.4: AC 11 covers mid-session writes (`/dev/full`) |
| A test that names no criterion | Every test names its AC |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 001.1 | Python tooling ([004](../../decisions/004-python-tooling-like-mealie.md)): uv pinned in `mise.toml`; ruff, mypy and pytest in a locked `dev` group in `uv.lock`, at Mealie's versions; a `py:check` mise task (ruff format and lint, mypy, pytest) with Mealie's settings, run by `make verify-fast` through `repo.mk`; the `.gitignore` entries; README "Getting started" says the first check makes `.venv`; `.claude/rules/python.md` for the rules the tools can't check | A failing test, a lint error, a type error and an unformatted file each turn `make verify-fast` red (AC 13); download sizes stated before any download | All four cases red, then green on a clean tree, with `.venv` present | ✅ 2026-12-12 |
| 001.2 | Built-in recipe and session moves: start, next, back, repeat, first and last step bounds | AC 1-5 tests fail first (no module); break: "next" moves two steps | AC 1-5 pass | ✅ 2026-12-12 |
| 001.3 | `respond`: the accepted forms; case, spaces and punctuation; quantity answers quoting the line; singular, plural or alias; an unknown name gets "the recipe doesn't say"; anything else "I can't do that yet." | AC 6-9 tests fail first; breaks: case-sensitive match, closest-match guess | AC 6-9 pass | ✅ 2026-12-12 |
| 001.4 | Text mode and turn log: `python3 -m cooking` reads standard input to its end; one JSON line per turn; path from `--log`, `TURN_LOG`, else `./turns.jsonl`; an unwritable path, at start or mid-session, exits non-zero naming it | AC 10-12 tests fail first; breaks: a field dropped, non-zero exit at end of input | AC 10-12 pass; the manual check in the pull request passes | ✅ 2026-12-12 |
| 001.5 | README "Running a session" and Status; `AGENTS.md` commands and rules folder; architecture diagram checked | None: documents | README Status matches the roadmap | ✅ 2026-12-12 |
| 001.6 | Review in a fresh context | Each finding gets an outcome below | All findings have outcomes | ✅ 2026-12-12 |
| 001.7 | Close the step and merge through a pull request | `make verify` green on the branch tip and in CI | Merged | ✅ 2026-12-12 |

## Evidence

What each row's checks showed: the failing run, the break, the passing run, and any measurement.

| ID | Evidence |
|---|---|
| 001.1 | uv 0.13.13 (17.32 MB) installed by `make setup` from `mise.lock`; `uv lock`: 14 packages; `.venv` 90 MB. `scripts/py-check_test.sh`: all 7 cases failed first (no `py-check` target), then passed. Breaks: `py-check` left out of `REPO_CHECKS` (the verify-fast case fails); mypy dropped from `py:check` (the type-error case fails). With `.venv` present, `make verify-fast` passes. A clean copy with no `.venv` passes `make setup` then `make verify-fast` |
| 001.2 | `tests/test_session.py` failed first: `ModuleNotFoundError: No module named 'cooking'`. With `cooking/recipe.py` and `cooking/session.py`: 20 passed in 0.03 s; ruff and mypy clean. Break: "next" moves two steps; 5 tests fail (`test_next_moves_exactly_one_step`). Restored: 20 passed |
| 001.3 | `tests/test_respond.py` failed first: `ModuleNotFoundError: No module named 'cooking.commands'`. With `respond`, `Session.how_much` and `Ingredient.called`: 59 passed in 0.14 s; the format check first caught one over-long line in the new test, fixed. Breaks: case-sensitive matching fails 6 tests; a closest-match guess fails 3 ("egg whites", "butt", "milks and honey"). Restored: 59 passed |
| 001.4 | `tests/test_turnlog.py` failed first: `No module named 'cooking.__main__'`; `tests/test_text_mode.py`, run alone, failed because `cooking` couldn't be run as a command. With `cooking/__main__.py` and `cooking/turnlog.py`: 65 passed in 0.13 s; mypy first caught a test helper whose iterator type clashed with `StringIO`, fixed. Breaks: `match_us` dropped from the record fails the every-field test; exit 1 at end of input fails the end-to-end test. A hand-run session wrote 6 log lines, `turns.jsonl` git-ignored; an unwritable `--log` exits 2 naming the path. Manual check passed 2026-12-12; its steps are in the pull request |
| 001.5 | README gains "Running a session" (commands as a table, the turn log and its path setting); Status says text mode is built and in review. `AGENTS.md` lists the run command. The architecture diagram already shows the cook, the session and the turn log, with Mealie dashed for the second milestone: no change. `make verify-fast` passes |
| 001.6 | Review in a fresh context, given only the branch and this folder: 6 findings (1, 2, 3, 4, 5, 6a, 6b, 6c below), each reproduced before its outcome. After the fixes: 67 tests pass, `make verify` passes, and a clean copy with no `.venv` passes `make setup` then `make verify-fast` on Python 3.14.10 |
| 001.7 | Pull request #1. CI on the branch: `make setup` installed Python 3.14.10 and uv from `mise.lock` on Ubuntu 24.04 (system Python 3.12), 67 tests passed, "verify: all checks passed", in 26 s. This commit closes the step (roadmap, spec, plan header, README Status); after its CI passes, `main` is fast-forwarded to it, so every hash in this plan stays as written |

## Deviations

| # | Date | Item | Deviation | Reason |
|---|---|---|---|---|
| 1 | 2026-12-12 | Docs | The docs went in as four commits, not the five proposed: decision 003 went in with 001 and 002 | `docs/decisions.md` lists all three, and each commit keeps its links and tables complete |
| 2 | 2026-12-12 | Spec | After approval, the spec's Decisions table gained records 004 to 008, replacing the line that called the turn-log path a setting; no criterion changed | Every choice the step makes gets a record, including those already proven |
| 3 | 2026-12-12 | 001.1 | `.venv` is made by the first `uv run` (the first `make verify-fast`), not by `make setup` | The `Makefile`'s `setup` recipe is common to every repo and can't be extended from `repo.mk`; uv makes it from `uv.lock` with no separate command |
| 4 | 2026-12-12 | 001.1 | pytest's `pythonpath = ["."]` added to Mealie's settings | Mealie installs its package; this repo doesn't (`package = false`), so tests import from the project root |
| 5 | 2026-12-12 | 001.1 | The test's first version expected ruff's "Would reformat" and checked verify-fast with `grep -q` in a pipe | ruff 0.17.6 prints "would be reformatted"; `grep -q` can end the pipe early, failing the case at random under `pipefail`. Both fixed before the test passed |
| 6 | 2026-12-12 | 001.6 | Python 3.14.10 was installed by the first `mise run` inside the test, before `make setup` ran | mise installs a missing pinned tool on first use; it is the same pinned, checksummed download `make setup` makes |
| 7 | 2026-12-12 | 001.7 | Mealie's pull request template adopted in this step, ahead of the trigger decision 002 first set; its heading for special notes is reworded to "Special notes for review", and its ASD-STE100 note waits for that convention's own trigger | Every pull request with code reads the same from the start; decision 002 is updated to match |
| 8 | 2026-12-12 | 001.7 | Merged by fast-forwarding `main` and pushing it, not by GitHub's merge button | `main` takes no merge commits, and a rebase or squash merge would change the hashes this plan cites; GitHub marks the pull request merged when its commits reach `main` |

## Review findings

| # | Finding | Outcome |
|---|---|---|
| 1 | A byte that isn't UTF-8 in the input crashed the turn-log write with a traceback (AC 11) | Fixed in `fbdc98c`: the log is written with `errors="backslashreplace"`; the new test failed first with `UnicodeEncodeError` |
| 2 | "how much 2 cups of flour?" got a reply holding "2 cups" (AC 7) | Fixed in `57bab27`: the reply no longer echoes the cook's words: "The recipe doesn't say how much of that."; 7 cases failed first |
| 3 | Python 3.14 wasn't installed by `make setup`; CI's Ubuntu 24.04 has 3.12, so uv would download one unstated | Fixed in `8a8d147`: Python 3.14.10 pinned in `mise.toml` (Mealie's version), `UV_PYTHON` and `UV_PYTHON_DOWNLOADS=never`; a new case failed first ("pins no python"), and pointing uv at another Python fails it |
| 4 | Decision 004 said `make setup` makes `.venv` and tools install with `uv sync` | Fixed in `8a8d147`: both lines now say the first `uv run --locked` makes `.venv` |
| 5 | Two tests named no acceptance criterion | Fixed in `6a4dc27` and `fbdc98c`: the path-order test is labelled AC 10; the recipe-size test is removed, since it checked content, not behaviour |
| 6a | `assert "Traceback" not in err` could never fail | Fixed in `fbdc98c`: removed; the protection is that `main` returns rather than raises |
| 6b | An empty `--log` or `TURN_LOG` silently falls back to the next setting | Fixed in the commit that adds this table: decision 008 and the README say an empty setting counts as unset |
| 6c | Closing standard output early ends in a `BrokenPipeError` traceback | Skipped: outside the acceptance criteria, and voice replaces standard output in step 002; noted in `AGENTS.md` Gotchas, in the commit that adds this table |
