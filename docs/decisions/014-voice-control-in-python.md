# 014. Voice control commands in Python

Date: 2026-12-13

## Status

Accepted

## Decision

The commands that start, stop and report on the voice parts, and the page's token endpoint,
are a Python module (`python -m voice start | stop | status`), in the same package and
toolchain as the voice agent.

Updated 2026-12-13: with one agent process ([decision 016](016-pipecat-over-websocket.md)) there is no server to
start beside it, no key pair and no token endpoint; the commands start, stop and report on
that one process, which serves the page itself. The reasons below that name `livekit-api`
and keys applied to the design this replaced; the choice of Python stands on the first two.

## Why

| Driver | What it means for this decision |
|---|---|
| The agent has to be Python | LiveKit Agents and faster-whisper are Python libraries ([decision 010](010-local-speech-in-process.md)), so the repo's setup already installs Python and its checks already cover it |
| One toolchain | The commands share the agent's settings, key handling and tests; ruff, mypy and pytest already check them ([decision 004](004-python-tooling-like-mealie.md)) |
| Tokens from LiveKit's own library | `livekit-api` signs the page's join tokens, maintained with the agent packages it is locked with |
| Keys never leave the process tree | `start` makes the key pair and passes it to the processes it starts through their environment ([decision 011](011-livekit-keys-per-start.md)); one program holds it from start to stop |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Start time | A Python interpreter's start per command, a fraction of a second, against the seconds the agent takes to load its models |
| Shipping | No single binary: the commands run from the project's environment, which `make setup` makes |

## Options rejected

| Option | Why it lost |
|---|---|
| A Go command | A real option: LiveKit's Go server library (`server-sdk-go` v2.20.1, Go module proxy, read 2026-12-13) signs tokens, and Go gives one binary. It adds a second language with its own toolchain (Go 1.27.5, 70.8 MB, go.dev, read 2026-12-13), linter and tests, while the agent still needs Python beside it |
| Shell scripts | Start, stop, health checks and a token endpoint with a secret in hand are hard to test well in shell, and the token still needs a library |

## Revisit when

- The voice parts are shipped to cooks as an installed program rather than run from a clone.
- The agent stops being Python.

Not a trigger: making replies faster. These commands run once per session, before the first
word, and no turn calls them; reply time is set by the speech models and end-of-speech
detection, measured as `reply_start_us` (step 002, AC 9) and tuned through
[decision 010](010-local-speech-in-process.md).
