# 023. A timer's length read from the step's text by fixed rules

Date: 2026-12-14

## Status

Accepted

## Decision

A timer's length is read from the current step's own text by fixed rules: a whole number, or a
range of two joined by "to" or a dash, then "second", "minute" or "hour" (singular or plural);
the first such length in the step counts, and a range times its shorter end while the reply
says the range as the recipe gives it.

Updated 2026-12-29: recipes from Mealie write ranges in more ways than the built-in one.

| Written | What happens | Why |
|---|---|---|
| "2 or 3 minutes" | A range, as with "to" | The timer ran for 3 minutes, the longer end |
| "1½ to 2 hours", "between 5 and 10 minutes" | No timer, and the reply says so | The rules can't read the shorter end, and the timer ran for the longer one, which can overcook |

Updated 2026-12-29: changed in part by [045](045-one-timer-per-step-fractions-read.md). Fractions such as "1½ to 2 hours" are read
now, and when a step gives more than one time, the reply says that only the first is timed.

## Why

| Driver | What it means for this decision |
|---|---|
| Answers only from the recipe | The length is the recipe's own words, never a default or a guess; a step with none gets no timer, and the reply says so |
| Steps are free text | The built-in recipe gives "20 seconds" and "2 to 3 minutes" inside sentences; Mealie's recipe steps are free text too, so the same rules carry over in M2 |
| Rules before models ([decision 005](005-commands-matched-by-rules.md)) | Same step, same length; testable with no model, network or cost |
| A range is a check, not a target | A cook timing "2 to 3 minutes" looks at the eggs at 2; timing the longer end can overcook, timing the shorter one costs only a look. The reply names the range so the cook knows to judge |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Coverage | Lengths in words ("two minutes"), fractions ("1½ hours") and compound lengths ("1 hour 20 minutes") get no timer until a recipe needs them |

## Options rejected

| Option | Why it lost |
|---|---|
| A length field added to each step of the built-in recipe | Exact, but Mealie's steps carry no such field, so M2 would need the rules anyway; two sources of truth meanwhile |
| A language model reading the step | A made-up length is the failure the recipe-only rule exists to stop; cost and latency for two numbers |
| The longer end of a range | Risks overcooking, which a later look can't undo |
| Asking the cook which end | A second turn by voice for every range, in the middle of cooking |

## Revisit when

- A recipe in use gives a length the rules miss (in words, a fraction, hours and minutes together).
- A step holds two lengths and the first is the wrong one.
