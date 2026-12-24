# voice-cooking

A hands-free voice cooking assistant that guides a cook through a Mealie recipe, answering only from the recipe.

It is for a home cook whose hands are busy: it reads a recipe one step at a time, takes
short commands ("next", "back", "repeat", "how much butter?", "start the timer"), and answers
only from that recipe, saying so when the recipe doesn't.

## Status

A cook can follow the built-in recipe by typing commands, or by voice in the browser, with one
timer taken from the step's own words and a page showing the current step and the timer.

| Part | State |
|---|---|
| Build, checks and CI (`make setup`, `make verify`) | Built |
| A cooking session in text mode, on one recipe built in | Built (step 001) |
| The same session by voice in the browser | Built (step 002) |
| One timer, and a page showing the current step | Built (step 003) |
| Version 1: one cook, one recipe, in the browser, with recipes from Mealie | In progress: the build and the guides are ready (step 004); replies that never claim more than is known, a page that shows when the microphone isn't heard, and running on a Mac, come next |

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
| Timer | `start the timer`, `set a timer` | Starts the one timer for the current step, as long as the step says; a range times its shorter end. On a step with no time, or while a timer runs, says so |
| Anything else | | "I can't do that yet." |

Case, surrounding spaces and trailing punctuation are ignored. `-B` keeps Python from writing
compiled files into the source folders. Text mode waits on the cook's typing, so a timer that
has ended is told before the reply to the next line typed.

The timer takes only the two forms speech-to-text hears reliably: "start timer" is often heard
as "Star Timer" ([decision 024](docs/decisions/024-timer-started-by-command.md)).

## By voice

The voice agent runs in the background and serves a page to the browser, on the same machine.
It needs `make setup` first: it refuses to start, naming what's missing, until the speech
models are installed.

```sh
uv run --locked python -B -m voice start    # prints: voice: serving http://localhost:7890 (pid N)
uv run --locked python -B -m voice status   # running, or not running
uv run --locked python -B -m voice stop     # prints: voice: stopped (pid N)
```

1. Open `http://localhost:7890` in Chrome or Edge, press **Start** and allow the microphone.
   The first connection loads the models, a few seconds; then the recipe's start is spoken.
2. Say a command from the table above, in the same words: "next", "how much butter?". The page
   shows the current step and the timer with the step it came from, and lists what was heard
   and the reply.
3. Press **Stop** to end the session, then stop the agent.

| Behaviour | Detail |
|---|---|
| Only a command gets a reply | Background speech is ignored, and logged as `unknown`; a command within it is still answered |
| A command said over a reply stops it | Speech that holds no command doesn't |
| The timer's end is spoken when it comes | Even over a reply, which stops; a command said over the announcement stops it in turn |
| Nothing leaves the machine | Whisper and Piper run on the CPU in the agent's process; it listens on the loopback address only and accepts only its own page. No outside connection was seen during a session ([decision 021](docs/decisions/021-onnxruntime-telemetry-off.md) turns off a library's telemetry) |
| A reply starts about 2 s after the cook stops | Median 2.01 s, 95th percentile 2.45 s, over 23 spoken commands on Ubuntu 26.04, x86-64, 8 cores; 0.8 s of it is the silence that ends an utterance |

Settings: `VOICE_PORT` (default 7890) and `VOICE_STATE_DIR` (default `.voice/`, which holds
the agent's log, `agent.log`). Spoken turns go to the turn log below.

## The turn log

The log is there to improve the assistant: it shows what cooks say, which words the rules miss, and
which background speech gets a reply by mistake. A person reads it to decide which rule to change
and what to test. The assistant doesn't learn from it or send it anywhere.

Every turn, typed or spoken, is appended to the turn log as one JSON line, at `--log PATH`,
else the `TURN_LOG` variable, else `./turns.jsonl`, which git ignores; an empty setting counts
as unset. Times ending `_us` are in microseconds.

| Field | On | Holds |
|---|---|---|
| `time` | Every line | When the turn ended, RFC 3339 with its offset |
| `input` | Every line | What the cook typed, or what speech-to-text heard; empty on a timer line |
| `action`, `reply` | Every line | What the session did, and what the cook was told |
| `step_before`, `step_after` | Every line | The step before and after the turn |
| `match_us` | Cook's turns | Time to choose the action |
| `turn_us` | Cook's turns | The whole turn: typed, from reading the line to writing the reply; spoken, from the end of speech to the last of the reply's audio |
| `source` | Every line | `text` (typed), `voice` (spoken), or `timer` (the timer's end, which is no cook's turn) |
| `stt_us` | Voice lines | Speech-to-text (STT) time: Whisper transcribing the utterance |
| `reply_start_us` | Voice lines | The cook's wait: from the end of speech to the first reply audio, text-to-speech (TTS) included |
| `timer_step` | Timer lines | The step the timer came from; `step_before` and `step_after` are where the cook was |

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
| git, make (3.82 or newer), jq | `sudo apt install git make jq` |
| bash (5 or newer) | Part of Ubuntu 26.04 |
| mise, which installs the pinned tools | `curl -fsSL https://mise.run \| sh` ([mise.jdx.dev](https://mise.jdx.dev)) |

| Command | When | Result |
|---|---|---|
| `make setup` | Once per clone | Installs the tools pinned in `mise.toml`, Python 3.14, uv and the speech models (about 211 MB) included, and the Python packages from `uv.lock` into `.venv` (about 600 MB), ending with "setup: done" |
| `make verify-fast` | Before each commit | Lint and tests |
| `make verify` | Before a pull request | Every check, the tests that load a speech model included, ending with "verify: all checks passed" |

How work is done here: [CONTRIBUTING.md](CONTRIBUTING.md). Decisions:
[docs/decisions.md](docs/decisions.md). What changed in each version: [CHANGELOG.md](CHANGELOG.md).
