# 015. Tests that load a speech model run in the full check only

Date: 2026-12-13

## Status

Accepted

## Decision

Tests that load a speech model are marked as such and run in `make verify` (before each pull
request, and in CI), not in `make verify-fast`, which runs before every commit; every other
test runs in both.

## Why

| Driver | What it means for this decision |
|---|---|
| The fast check runs constantly | `make verify-fast` runs before each commit and at the end of each change made by a coding agent; it has to stay in seconds to be run at all |
| Models are slow to load | Whisper and Piper load hundreds of megabytes before the first test can run; their tests are measured in step 002 |
| Nothing merges untested | `make verify` is the gate for every pull request and CI runs it, so a speech failure is caught before it reaches `main` |
| Most of the voice code needs no model | The turn handler, the turn log, settings, keys and tokens are tested with stand-ins on every commit |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Later failures | A commit that breaks speech recognition passes the fast check; the failure shows at the pull request or in CI, a few commits later |
| Discipline | Every model-loading test carries the marker; one without it slows every commit until it is found |

## Options rejected

| Option | Why it lost |
|---|---|
| Every test in the fast check | Model load time on every commit, before the time is even measured |
| Model tests only by hand | Criterion 4 of step 002 has to run with no microphone, in the gate |

## Revisit when

- The model tests, measured, take a few seconds or less: then they join the fast check.
- A speech failure reaches a pull request that the fast check would have stopped.
