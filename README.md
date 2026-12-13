# voice-cooking

A hands-free voice cooking assistant that guides a cook through a Mealie recipe, answering only from the recipe.

It is for a home cook whose hands are busy: it reads a recipe one step at a time, takes
short commands ("next", "back", "repeat", "how much butter?"), and answers only from that
recipe, saying so when the recipe doesn't.

## Status

A cook can follow the built-in recipe by typing commands; voice is next.

| Part | State |
|---|---|
| Build, checks and CI (`make setup`, `make verify`) | Built |
| A cooking session in text mode, on one recipe built in | Built (step 001) |
| The same session by voice in the browser | Planned (step 002) |
| One timer, and a page showing the current step | Planned (step 003) |
| Version 1: one cook, one recipe, in the browser, with recipes from Mealie | Planned, after the first milestone |

Where the work stands: [docs/roadmap.md](docs/roadmap.md).

## Running a session

Text mode needs only Python 3.14, from `make setup` or the system: no network, no account.

```sh
python3 -B -m cooking                       # type commands; Ctrl-D ends the session
python3 -B -m cooking --log /tmp/t.jsonl < script.txt
```

| Command | Forms accepted | Reply |
|---|---|---|
| Next | `next`, `next step` | The next step; on the last step, says so |
| Back | `back`, `go back`, `previous` | The step before; on the first step, says so |
| Repeat | `repeat`, `repeat that`, `again` | The current step again |
| Quantity | `how much <ingredient>?`, `how much <ingredient> do I need` | The ingredient line, or "The recipe doesn't say how much of that." |
| Anything else | | "I can't do that yet." |

Case, surrounding spaces and trailing punctuation are ignored. Every turn is appended to the
turn log as one JSON line (time, input, action, reply, step before and after, `"source": "text"`,
and the timings `match_us` and `turn_us`, where `_us` means microseconds) at `--log PATH`, else the `TURN_LOG` variable, else `./turns.jsonl`, which git
ignores; an empty setting counts as unset. `-B` keeps Python from writing compiled files into the source folders.

## How it behaves

| Rule | Example |
|---|---|
| Answers come only from the recipe, quoting the line used | "How much butter?" gets "The recipe says: 2 tablespoons butter." |
| When the recipe doesn't say, it says so and doesn't guess | "How much flour?" gets "The recipe doesn't say how much of that." |
| Commands are matched by simple rules; anything else gets a fixed reply | "Sing a song" gets "I can't do that yet." |
| Code changes the session, never a model | One "next" moves exactly one step |
| Everything runs on one machine, at no cost, with no account | |

## Not planned

Substitutions, scaling servings, languages other than English, accounts, mobile apps and
changes to Mealie itself.

## Getting started

Measured on Ubuntu 26.04, x86-64. Needs:

| Tool | Install |
|---|---|
| git, make, jq | `sudo apt install git make jq` |
| mise, which installs the pinned tools | `curl -fsSL https://mise.run \| sh` ([mise.jdx.dev](https://mise.jdx.dev)) |

| Command | When | Result |
|---|---|---|
| `make setup` | Once per clone | Installs the tools pinned in `mise.toml`, Python 3.14, uv and the speech models (about 211 MB) included, ending with "setup: done" |
| `make verify-fast` | Before each commit | Lint and tests; the first run makes `.venv` from `uv.lock` (about 600 MB) |
| `make verify` | Before a pull request | Every check, the tests that load a speech model included, ending with "verify: all checks passed" |

`make setup` currently prints a deprecation warning for actionlint, the workflow linter. It's
harmless; the replacement is tracked in
[issue 3](https://github.com/cferrante/voice-cooking/issues/3).

How work is done here: [CONTRIBUTING.md](CONTRIBUTING.md). Decisions:
[docs/decisions.md](docs/decisions.md).
