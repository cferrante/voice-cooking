# 003. Python for the cooking session core

Date: 2026-12-12

## Status

Accepted

## Decision

The cooking session (recipe state, command matching and the turn log) is written in Python,
with only the standard library at run time.

## Why

| Driver | What it means for this decision |
|---|---|
| The voice step runs on LiveKit Agents | Published for Python (`livekit-agents` on PyPI) and Node (`@livekit/agents` on npm), with no Go module (checked on PyPI, npm and pkg.go.dev, 2026-12-10). A Python core runs in the agent's own process, with no second service and no protocol between them |
| Mealie is written in Python | Code offered to Mealie later ([decision 001](001-build-on-mealie.md)) fits its tooling ([decision 002](002-mealie-conventions-when-needed.md)) |
| The logic is small and pure | State moves, string matching and one log line per turn: fast enough in Python, and testable with no dependency at run time |

## Cost

| Item | Cost |
|---|---|
| Money | None: Python 3.14.4 is part of the platform (Ubuntu 26.04, x86-64, measured 2026-12-12) |
| Tooling | uv, ruff, mypy and pytest arrive with this code, as decision 002 sets; their download sizes are measured in step 001's plan |

## Options rejected

| Option | Why it lost |
|---|---|
| Go | A single binary and the usual first choice, but the voice framework has no Go agent SDK, so a Go core would run as a separate service with its own protocol |
| Node | Supported by the voice framework, but offers nothing over Python here and is a second runtime to install |

## Revisit when

- LiveKit Agents drops its Python package, or publishes a Go one.
- The session core has to run outside the agent's process.
