# 024. The cook starts the one timer with a command

Date: 2026-12-14

## Status

Accepted

## Decision

The cook starts the timer for the current step by saying "start timer", "start the timer",
"set a timer" or "set the timer", a command beside the four ([decision 005](005-commands-matched-by-rules.md)); the
timer never starts on its own, and only one runs at a time.

## Why

| Force | What it means here |
|---|---|
| The cook decides when time starts | Step 3 reads "Pour in the eggs and leave them for 20 seconds": the time starts once the eggs are in the pan, not when the cook hears the step |
| Moving through steps stays safe | "next" and "back" only move; going back over a step to hear it again never starts or restarts a timer |
| One timer before several | A second start while one runs is refused and the reply says how long is left, so a misheard or repeated command never resets a running timer |
| Rules, as for the four | Four fixed phrases, matched exactly; by voice, the command interrupts a reply like the others ([decision 019](019-voice-answers-commands-only.md)) |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Wording | The first milestone's "four commands" gains a fifth, for the timer; the roadmap's M1 row says so |
| Speaking | The cook says one more thing per timed step |
| Recovery | No cancel, pause or restart until M2: a timer started too early runs to its end |

## Options rejected

| Option | Why it lost |
|---|---|
| Start on reaching a step whose text has a length | Keeps four commands, but starts before the cook has acted, and "back" then "next" would restart it |
| A timer by voice to any length ("set a timer for 10 minutes") | A length the recipe doesn't give, and number parsing by voice; M2's several named timers take it up |
| Cancel, pause, resume and restart now | Three or four more commands before the first milestone runs end to end; left for M2 |

## Revisit when

- M2's several named timers start.
- Turn logs show cooks restarting or cancelling a timer, or saying a start form not in the list.
