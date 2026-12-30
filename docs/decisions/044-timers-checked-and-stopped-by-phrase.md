# 044. Fixed phrases check and stop timers, and an unclear "stop" changes nothing

Date: 2026-12-29

## Status

Accepted

## Context

A timer that was started too early runs to its end, and the time left is only on the page
([decision 024](024-timer-started-by-command.md)). With several running, the cook needs both by voice, and "the timer"
no longer says which one.

## Decision

Fixed phrases check every timer or stop one, and when it isn't clear which one "stop the timer" means, none is stopped
and the reply names those running.

| Command | Forms |
|---|---|
| Check | "how long is left", "how long is left on the timer", "how much time is left", "check the timer", "check the timers" |
| Stop, with one timer | "stop the timer", "cancel the timer" |
| Stop, by name | "stop the step 3 timer", "stop step 3 timer" and "stop the timer for step 3", or each with "cancel", with the number as a digit or a word |

"Stop the timer" is also unclear in the 30 seconds after the cook is told that a timer has ended, unless another has been
started since: the cook probably means the one being announced. The reply then says which is done and which still runs.

Time left is told to the nearest minute, as "about 12 minutes", and in seconds only under a minute.

## Why

| Driver | What it means for this decision |
|---|---|
| Stopping the wrong timer can't be undone | The time already counted is lost, so a guess is worse than a second question |
| People say "stop the timer" to an alarm | With one other timer running, taking the words literally would stop the wrong one |
| A spoken time is old by the time it is heard | With three timers, the reply takes about 9 seconds to say, measured 2026-12-30 in Piper's voice, while the page keeps counting. An exact time would be wrong by then, and longer than what is left |
| Rules before models ([decision 005](005-commands-matched-by-rules.md)) | Same words, same action, with no model |
| Only forms that are heard reliably | Each form was said 20 times by Piper and heard by Whisper `base.en`, 2026-12-29 and 2026-12-30 (below) |
| Silence hides a timer that still runs | By voice, words that aren't a command get no reply, so a cook whose "stop" isn't known can't tell. The likely wordings are accepted for that reason |

In short: each accepted form was taken as said 18 to 20 times in 20. "Stop all timers" and "cancel timer three" were taken
less often, so they aren't accepted.

| Form | Taken as said, of 20 |
|---|---|
| "how long is left", "how much time is left", "check the timer", "check the timers", "stop the timer" | 20 each |
| "cancel the timer" | 19 |
| "stop the step three timer" | 20 |
| "stop the step five timer" | 19 |
| "cancel the step three timer" | 19 |
| "cancel the step five timer" | 20 |
| "cancel the step twelve timer" | 19 |
| "stop the timer for step five", "stop the timer for step three", "cancel the timer for step three" | 20 each |
| "stop step three timer", "cancel step five timer" | 19 each |
| "stop step five timer" | 18 |
| "cancel step three timer", "how long is left on the timer" | 20 each |
| "stop all timers", not accepted | 17 |
| "cancel timer three", not accepted | 15 |

Whisper writes the number mostly as a digit and sometimes as a word, so both count. Most misses were "tiner" for "timer".
As in decision 024, no misheard form is added. "Start the timer", for comparison, was taken 19 times.

## Cost

| Item | Cost |
|---|---|
| Money | None |
| An extra turn | With several timers, a bare "stop the timer" takes a second sentence |
| The 30 seconds | A choice, not a measurement: long enough for the announcement and the cook's answer. In that time, a cook who does mean the other timer has to name it |
| Rounding | A spoken time can be half a minute off. The page shows the exact one |
| Background speech | "How long is left?", said to someone else in the room, gets a reply. It changes nothing in the session |

## Options rejected

| Option | Why it lost |
|---|---|
| Stop the timer of the current step | The cook has often moved on, so it could be the wrong one |
| Stop the one that ends next | The same, and the cook can't tell which that is |
| "How much longer?" as a form of "how long is left" | Heard 20 times in 20, but common in talk that isn't meant for the assistant, and [decision 028](028-questions-answered-by-rule-and-wait.md) keeps it silent |
| Pause, resume and restart now | Three more commands that no cook has asked for. Stopping and starting again covers a restart |

## Revisit when

- Turn logs show other words for the same thing, or cooks asking to pause.
- Turn logs show cooks naming a timer twice to stop it.
