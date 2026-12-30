# 024. The cook starts the one timer with a command

Date: 2026-12-14

## Status

Accepted

## Decision

The cook starts the timer for the current step by saying "start the timer" or "set a timer", a
command beside the four ([decision 005](005-commands-matched-by-rules.md)); the timer never starts on its own, and
only one runs at a time.

Updated 2026-12-14: "start timer" and "set the timer" were dropped, and no misheard form was
added. Said by Piper and heard by Whisper `base.en`, 20 times each, the forms were taken as a
command as follows; every one of the four commands' forms was taken 20 times in 20.

| Form | Taken as the command | Heard otherwise |
|---|---|---|
| "start the timer" | 20 of 20 | |
| "set a timer" | 20 of 20 | |
| "set the timer" | 19 of 20 | "Sit the timer." |
| "start timer" | 0 of 20 | "Star Timer" 18 times, "Start Tiner", "Star Tiner"; once also "Tartiner." |

Over 100 runs each, with the tests' pauses around the speech, "start the timer" was taken 98
times ("Tarte the timer" twice) and "set a timer" 99 times ("at a timer." once); "next", for
comparison, 100 times. Twenty runs bound a miss rate only below about 15%, so the larger count is
the one to rely on.

Accepting "Star Timer" would still miss about 1 run in 10, and each further mishearing added
would be a guess, which [decision 005](005-commands-matched-by-rules.md) rules out; a form that misses also makes the spoken
test fail at random.

Updated 2026-12-29: changed in part by [042](042-timer-for-each-step.md), which lets each step have a timer running, and by
[044](044-timers-checked-and-stopped-by-phrase.md), which adds phrases to check and stop them. How a timer starts is unchanged.

## Why

| Driver | What it means for this decision |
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
- Turn logs show cooks restarting or cancelling a timer, or saying a start form not in the list,
  such as "start timer": a real voice may be heard better or worse than Piper's.
