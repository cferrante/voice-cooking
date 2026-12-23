# 006. A session core with no input or output

Date: 2026-12-12

## Status

Accepted

## Decision

The session core (recipe, session state, matching) reads no input, writes no output, opens
no files and reads no clock; text mode and later voice pass words in and get a reply out.

## Why

| Driver | What it means for this decision |
|---|---|
| Text now, voice next | The same core sits behind text mode in step 001 and voice in step 002, unchanged |
| Deterministic tests | With no clock or files inside, a test of the core is a function call and an equality check |
| One place for side effects | The edges (`__main__.py`, later the voice agent) take their input, output and environment as arguments, so they are tested without a terminal |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Code | The edges pass time and streams in, a little more code than reading them directly |

## Options rejected

| Option | Why it lost |
|---|---|
| A command-line program that reads and prints inside the session | Quickest to write, but voice would need the session rewritten, against the rule that code changes step by step |

## Revisit when

- The core has to own a clock, as timers may in step 003; the clock is then passed in.
