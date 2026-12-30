# 042. Each step has its own timer, named by its step

Date: 2026-12-29

## Status

Accepted

## Context

A cook may have rice on the stove while something else is in the oven, but the session holds one timer
([decision 024](024-timer-started-by-command.md)). With several, the cook has to know which one has ended, and be able
to name one by voice.

## Decision

Each step can have one timer of its own, any number of steps can have one running, and a timer's name is its step: "the
step 4 timer". The page shows beside it the recipe's sentence that gives the time.

A timer runs until its time is up or the cook stops it. "Next", "back" and starting another step's timer don't affect it.

## Why

The counts below come from one fixed set, read on 2026-12-29: the built-in recipe, and the 11 English recipes in
[Mealie's own test data](https://github.com/mealie-recipes/mealie/tree/e2033b2d67f472e07234d47161ec48cb23eaee15/tests/data/json).
The twelfth recipe there is in German, which the assistant doesn't support ([decision 046](046-english-only.md)), so it is left out here and in
[the checks of each step](../../CONTRIBUTING.md#the-sample-recipes). These aren't the 12 recipes in
[the results](../results.md#recipes-checked), where a note says why.

`length_in`, in `cooking/timer.py`, was run on each step as it was in version 0.3.0, before it could read fractions
([decision 045](045-one-timer-per-step-fractions-read.md)), and found a time in 21 of the 64 steps. A later version, or other
recipes, give other counts. The decision needs only what the set shows: many steps name no single ingredient beside the time,
and every step has a number.

| Driver | What it means for this decision |
|---|---|
| A name must always exist, and never be wrong | Every timer has a step. Only 5 of the 21 sentences that give a time name exactly one listed ingredient; 11 name none, and 5 name two or more |
| A name must be easy to say and to hear | "The step 3 timer" was heard right by Whisper in 19 of 20 tries, or more, for the three step numbers tried |
| Two timers never share a name | One for each step makes this true with no numbering of timers |
| A repeated command mustn't restart a timer | "Start the timer" on a step whose timer runs is still refused, as in decision 024 |
| An announcement should be short | The name alone takes 1.7 s in Piper's voice. With the recipe's sentence it takes a median of 7.4 s, and up to 15.2 s, during which another timer may end |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Remembering | A cook who has moved on may not recall what step 4 was. They look at the page, which isn't hands-free |
| Steps with several times | 8 of the 21 steps with a time give more than one, and only the first is timed ([decision 045](045-one-timer-per-step-fractions-read.md)) |

## Options rejected

| Option | Why it lost |
|---|---|
| Name it after the food: "the rice timer" | Only 5 of 21 sentences give one clear name. Rules that choose among several, or find none, would sometimes give a wrong name |
| Say the recipe's sentence too, when the timer ends | It tells the cook what the timer was for without a look at the page, but takes four times as long |
| The cook gives the name: "start the rice timer" | The cook must invent a name and repeat it exactly, and the speech model must hear it the same way twice |
| Number the timers in the order they start | A second set of numbers beside the steps, easy to confuse with them |

## Revisit when

- Cooks ask what a timer was for, or go to the page after an announcement to find out.
- A step can have more than one timer.
