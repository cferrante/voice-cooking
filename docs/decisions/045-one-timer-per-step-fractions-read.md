# 045. A step's first time is the one timed, and fractions are read

Date: 2026-12-29

## Status

Accepted

## Context

Some steps give several times: "cook until golden brown, 2 to 3 minutes", then "until reduced by half, 1 to 1 ½ hours".
The rules time only the first ([decision 023](023-timer-length-from-step-text.md)) without saying so, and can't read the
second at all, even in a step of its own.

## Decision

A step still has one timer, for the first time it gives. When the step gives more than one, the reply says that only the
first is timed. Fractions of an hour, a minute or a second are now read.

| Written | Read as |
|---|---|
| "1 to 1 ½ hours" | 1 hour, the shorter end |
| "1½ hours", "1 ½ hours", "1 1/2 hours", "1.5 hours" | 1 hour 30 minutes |
| "1½ to 2 hours" | 1 hour 30 minutes |
| "1/2 hour", "½ hour" | 30 minutes |
| "1-1/2 hours" | No timer: it may mean one and a half, or a range |
| "1 plus 1/2 hours", "1 & 1/2 hours", "one 1/2 hour" | No timer: the fraction alone would be too short |

Someone who wants a timer for each time splits the step in Mealie before the session.

## Why

| Driver | What it means for this decision |
|---|---|
| The cook must know what isn't timed | A cook who hears "Timer started" may think that the broth is being timed, not the garlic |
| Long times are often written with fractions | Without them, splitting the step in Mealie wouldn't help: the hour and a half would still get no timer |
| Most steps give one time | In the set described in [decision 042](042-timer-for-each-step.md#why), 8 of the 21 timed steps give more than one. Other recipes give other counts |
| Several timers in one step need a conversation | The assistant would have to offer the times, and the cook choose one by its length |
| It can change later | The session holds a list of timers, each with its own name. Nothing that announces, shows, checks or stops one relies on there being one for each step |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Work for a person | Splitting a step by hand in Mealie. The recipe check counts the steps that may need it |
| The first time can be the wrong one | In one of the 8 it is "turning every 5 minutes", not the cooking time. The reply says the length, so the cook can stop it |
| Other times that are missed | A time in words or shortened, such as "ten minutes" or "25 min", isn't read, so the reply doesn't mention it |

## Options rejected

| Option | Why it lost |
|---|---|
| The cook chooses by length: "start the 1 hour timer" | The likely next move, and heard right in a first trial, but it adds a conversation and longer names before any cook has asked |
| "Start the timer" again starts the step's next time | The first isn't always wanted, some times are alternatives ("5–6 minutes for one potato or 7–8 minutes for two"), and a repeated command would start a timer by mistake |
| Refuse a recipe that has such a step | It would turn away many recipes for a limit that a cook can work around |
| Say nothing about the other times | The cook finds out when the food is overcooked |

## Revisit when

- A cook asks for a second timer in a step.
- The test set in M3 shows recipes that can't be followed without one.
