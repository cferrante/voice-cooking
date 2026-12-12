# Step 001: cooking session in text mode

## Status

Approved

## Outcome

A home cook can follow one simple recipe from the first step to the last by typing four short
commands, and every turn is logged so the session can be checked afterwards. This is the
core that step 002 puts voice in front of.

## Scope

| Part | What it does |
|---|---|
| One recipe built in | Soft scrambled eggs: six ingredients and six steps, written for this repo |
| Text mode | Reads one command a line from standard input and writes replies to standard output, so a session can be typed live or piped from a script |
| Four commands, matched by rules | "next", "back", "repeat" and "how much X?", with no language model |
| A fixed reply for anything else | "I can't do that yet." |
| Turn log | One JSON line per turn, at a path that is a setting |
| Python tooling | uv, ruff, mypy and pytest as Mealie runs them, through a mise task run by `make verify-fast` ([decision 004](../../decisions/004-python-tooling-like-mealie.md)) |

## Out of scope

| Left out | Taken up in |
|---|---|
| Speech in and out, in the browser | Step 002 |
| A timer, and a page showing the current step | Step 003 |
| Recipes from Mealie, several timers, interruptions, a synced screen | M2, version 1 |
| A language model for questions the rules can't match | Not before M2, and only if matching falls short |
| Substitutions, scaling servings, other languages, accounts | Not planned |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | A new session | It starts | It prints the recipe's title and "Step 1 of N" |
| 2 | Step k of N, k < N | The cook sends "next" | The session moves to step k+1 and prints it: exactly one step per command |
| 3 | The last step | The cook sends "next" | The step doesn't change and the reply says it is the last step |
| 4 | Step k, k > 1 | The cook sends "back" | The session moves to step k-1 and prints it; at step 1 the step doesn't change and the reply says it is the first step |
| 5 | Any step | The cook sends "repeat" | The current step is printed again and doesn't change |
| 6 | An ingredient in the recipe | The cook asks "how much <ingredient>?" | The reply gives the quantity by quoting that ingredient line |
| 7 | A name not in the ingredient list | The cook asks "how much <name>?" | The reply says the recipe doesn't say, and gives no quantity |
| 8 | Any other input, an empty line included | It is sent | The reply is "I can't do that yet." and the step doesn't change |
| 9 | Any command | It is matched | Letter case, surrounding spaces and trailing punctuation are ignored; accepted forms: "next" / "next step"; "back" / "go back" / "previous"; "repeat" / "repeat that" / "again"; "how much <x>" / "how much <x> do I need"; singular or plural ingredient names |
| 10 | A session | Each turn ends | One JSON object is appended to the turn log on its own line: time (RFC 3339 with offset), input, action, reply, step before and after, and the time to choose the action and for the whole turn, in microseconds |
| 11 | A turn log path that can't be written | The session starts, or a write fails mid-session | It exits non-zero with a message naming the path |
| 12 | A script that sends "next" to the last step, with one "back", one "repeat" and one quantity question on the way | It is piped in | The session reaches the last step and exits zero at the end of input |
| 13 | A failing test, a lint error, a type error or an unformatted file | `make verify-fast` runs | It fails, naming the problem |

## Constraints

| Constraint | Limit |
|---|---|
| Platform | Ubuntu 26.04, x86-64, 8 cores; Python 3.14.4 (measured 2026-12-12) |
| Network and services | None at run time; the tools download once, at setup, pinned |
| Run-time dependencies | The standard library only; uv, ruff, mypy and pytest are development tools |
| Ports | None opened in this step |
| Tests | Every criterion is a test in `make verify-fast`, with no microphone and no network |
| Cost | None |

## Decisions

| Decision | Record |
|---|---|
| Build on Mealie, as a separate add-on that uses its API | [001](../../decisions/001-build-on-mealie.md) |
| Mealie's conventions, each adopted when a step needs it | [002](../../decisions/002-mealie-conventions-when-needed.md) |
| Python for the cooking session core | [003](../../decisions/003-python-session-core.md) |
| Python tooling as Mealie runs it: uv, ruff, mypy and pytest | [004](../../decisions/004-python-tooling-like-mealie.md) |
| Commands matched by fixed rules, with no language model | [005](../../decisions/005-commands-matched-by-rules.md) |
| A session core with no input or output | [006](../../decisions/006-session-core-without-io.md) |
| One recipe built into the program for the first milestone | [007](../../decisions/007-one-recipe-built-in.md) |
| The turn log as JSON Lines in one file, path a setting | [008](../../decisions/008-turn-log-json-lines.md) |
