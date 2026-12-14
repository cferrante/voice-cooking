# Step 003: one timer and the step page

## Status

Approved

Amended 2026-12-14 for [decision 024](../../decisions/024-timer-started-by-command.md)'s update: the timer command
has two forms, the two speech-to-text heard most reliably.

Amended 2026-12-14: criterion 13 added, for a turn cut short when the page closes; every turn is
logged (M1's outcome).

## Outcome

A home cook can start one timer for the step they are on, taking its length from the recipe's
own words, and hears it announce itself when it ends, even over a reply. The browser page shows
the current step's text and the timer counting down, kept in step with what the cook hears.
With this step, M1's outcome holds end to end by voice.

## Scope

| Part | What it does |
|---|---|
| Timer length from the step | Fixed rules read a length from the current step's text ("20 seconds", "2 to 3 minutes"); a range times its shorter end, and the reply says the range; a step with none has no timer. No model, no guess ([decision 023](../../decisions/023-timer-length-from-step-text.md)) |
| Starting the timer | One more command beside the four: "start the timer" or "set a timer"; the cook says it when ready, not on reaching the step ([decision 024](../../decisions/024-timer-started-by-command.md)) |
| One timer in the session core | The session holds at most one timer: its length, the step it came from and when it started. The core reads no clock: each edge passes the time in ([decision 025](../../decisions/025-timer-in-core-time-passed-in.md)) |
| Announcement | When the timer ends, the agent speaks it, stopping any reply playing; the cook can cut the announcement short with a command, like any reply ([decision 019](../../decisions/019-voice-answers-commands-only.md)) |
| Step page | The agent's existing page shows "Step N of M" with the step's full text and, apart from it, the timer with the step it came from and its time left, then "done"; updated on every reply and when the timer ends. Plain HTML and JavaScript, no build step |
| Turn log | A timer's start is logged as the cook's turn; its end is logged as a line with `source` `"timer"`, by voice and in text mode |
| Text mode | The same command and timer; text mode waits on the cook's typing, so a timer that has ended is printed before the reply to the next input ([decision 025](../../decisions/025-timer-in-core-time-passed-in.md)) |

## Out of scope

| Left out | Taken up in |
|---|---|
| Several timers, named timers, a timer set by voice to any length ("10 minutes") | M2, version 1 |
| Pausing, resuming, restarting or cancelling a timer | M2, version 1 |
| Asking how long is left | M2, version 1; the page shows the time left |
| Ingredients on the page, a screen pushed over a separate channel | M2, version 1 |
| A page in text mode | Not planned: text mode prints the step already |
| Recipes from Mealie, whose steps are free text the same rules read | M2, version 1 |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | Each step of the built-in recipe | Its length is read | Step 3 gives 20 seconds, step 5 gives 2 minutes (the shorter end of "2 to 3 minutes", the reply saying the recipe's range), and the other four give none |
| 2 | A step with a length, no timer running | The cook says any of the timer command's forms | The reply says the length as the recipe gives it, and the session holds one timer ending that long after the time passed in |
| 3 | A step with no length | The cook starts the timer | The reply says the recipe gives this step no time, and no timer starts |
| 4 | A timer running | The cook starts the timer again, on any step | The reply says a timer is already running and how long is left; the running timer is unchanged |
| 5 | A timer running | The cook moves to another step | The timer keeps running |
| 6 | A timer running, the agent connected | Its time passes | The cook hears it end, naming the step it came from, within 1 second of its end; tested with a fake clock and stand-in speech, plus a manual check |
| 7 | A reply playing | The timer ends | The reply stops and the announcement plays; a command said over the announcement stops it, as with any reply. Tested with stand-in speech, plus a manual check |
| 8 | The page connected | The session starts, any reply is sent, or the timer starts or ends | The page shows "Step N of M" and that step's full text and, apart from it, the timer with the step it came from ("Step 3 timer: 0:14 left", then "Step 3 timer: done"), even when the current step is another one. Manual check, plus a test of the messages the page receives |
| 9 | A timer that starts and ends | Its lines are read from the turn log | The start is a cook's turn with action `timer_start`; the end is one line with `source` `"timer"` and action `timer_done`, holding the step it came from |
| 10 | The page closed, or the agent stopped, with a timer running | The timer's time passes | Nothing is spoken or logged for it, and no task is left running |
| 11 | Any change | The tests run | The session core still reads no clock, and imports the standard library only |
| 12 | Text mode, a timer started | The cook's next input comes after the timer's end | The timer's end is printed, and logged as in 9, before that input's reply; an input before the end prints nothing for the timer. Tested with a fake clock |
| 13 | A reply or an announcement being made or played | The page closes | Its line is in the turn log once, before the agent lets the page go: not later, and not lost |

## Constraints

| Constraint | Limit |
|---|---|
| Platform | As step 002: the browser and the agent on one machine; tested on Ubuntu 26.04, x86-64, 8 cores, no GPU, the browser on the host system of a Linux virtual machine behind NAT |
| Port | No new one: the page and the timer's messages use the agent's `VOICE_PORT` (default 7890) |
| Downloads | None: no new package, model or tool |
| Session core | `cooking/` keeps no input or output and the standard library only ([decision 006](../../decisions/006-session-core-without-io.md)): time is passed in |
| Tests | Every criterion not marked manual is a test in `make verify-fast`, with a fake clock: no test waits for real time |
| Cost | None in money |

## Decisions

| Decision | Record |
|---|---|
| A timer's length read from the step's text by fixed rules; a range times its shorter end | [023](../../decisions/023-timer-length-from-step-text.md) |
| The cook starts the one timer with a command, beside the four | [024](../../decisions/024-timer-started-by-command.md) |
| The timer lives in the session core, the time passed in; the agent announces its end on time, text mode at the next input | [025](../../decisions/025-timer-in-core-time-passed-in.md) |
