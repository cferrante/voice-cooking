# 025. The timer lives in the session core, with the time passed in

Date: 2026-12-14

## Status

Accepted

## Decision

The session core holds the one timer (its length, its step and when it started) and takes the
current time as an argument wherever a timer is started or checked; it still reads no clock
([decision 006](006-session-core-without-io.md)). The voice agent owns the clock and announces the end on time;
text mode, which waits on the cook's typing, prints an ended timer before the reply to the next
input.

Updated 2026-12-29: changed in part by [042](042-timer-for-each-step.md), under which the core holds one timer for each step, and
by [043](043-timer-ends-wait-their-turn.md), under which an end waits for another's announcement. The time is still passed in.

## Why

| Driver | What it means for this decision |
|---|---|
| One timer, two edges | Text mode and voice share the session core, so the timer's rules (one at a time, which step, what the reply says) are written and tested once |
| Deterministic tests ([decision 006](006-session-core-without-io.md)) | With the time an argument, a test of the timer passes two numbers and checks the reply; no test waits for real time |
| Timers run outside any model | The agent's code, not a model, decides when a timer ends and speaks it, even over a reply |
| Text mode reads a line at a time | It has no moment to speak between inputs without a second thread writing to the same output; the next input is the first point it can tell the cook |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Code | The agent runs one task per session that waits for the timer's end and is cancelled when the page closes or the agent stops |
| Text mode | A timer's end is shown only when the cook next types, so text mode is for tests and checks, not for cooking by the clock |

## Options rejected

| Option | Why it lost |
|---|---|
| The timer in the voice agent only, the core only reading the length | Text mode would get no timer, and its rules would live in the agent, tested only through it |
| A clock function held by the session | Hides time inside the core; a test then has to swap a function rather than pass a number |
| A thread in text mode printing the end on time | Two writers to one output, ordering to test, for a mode that exists for tests |

## Revisit when

- M2's several timers need a schedule the core can't express as "started at, lasts".
- Text mode is used for cooking, not only for tests.
