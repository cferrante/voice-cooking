# Results

What was measured each time the assistant was run against its targets, one row a run, newest last. A row is
never edited or removed: a mistake gets a dated note under the table.
[When a run is needed](../CONTRIBUTING.md#measuring) is in the contributing guide.

## Targets

Milestones M3 and M4 of the [roadmap](roadmap.md) close only when theirs are met.

| Measure | Target | Milestone | What counts |
|---|---|---|---|
| Right step | 98% | M3 | "next", "back" and "repeat" that lead to the step they should |
| Quantity | 95% | M3 | Questions about an ingredient the recipe lists that get the recipe's own line |
| Timers | 100% | M3 | Timers announced within a second of their length |
| Made-up answers | 0 | M3 | Replies giving a quantity, time or step that the recipe doesn't |
| Longest wait | Under 2 s | M3 | From the end of speech to the first sound of the reply, measured in the assistant, so without the trip to the browser |
| Finished by voice alone | 4 of 5 cooks | M4 | Cooks who finish the meal and touch the screen only to start |

## Kinds of run

| Kind | How | What it can't show |
|---|---|---|
| Scripted | A fixed conversation, typed or in a synthetic voice, with the right answer known for each line. [How to run it](../CONTRIBUTING.md#measuring) | Words misheard from a real voice |
| Read aloud | A person reads a printed script, so a command that was misheard is counted | How cooks speak when nobody gives them the words |
| Free | A person uses the assistant as they like, counted from the [turn log](turn-log.md) | A misheard "next", "back" or "repeat", since nothing says what was meant: "Right step" may read too high |

## Runs

Counts, not percentages, as most runs are small.

| Date | Version | Kind | Recipe | Voice and device | Right step | Quantity | Timers | Made-up answers | Longest wait |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-28 | 0.2.0 ¹ | Free | Built-in eggs | One person, laptop A | 4 of 4 | 3 of 6 | 1 of 1 | 0 | 1.5 s |
| 2026-12-28 | 0.2.0 ¹ | Free | Built-in eggs | The same person, laptop B | 5 of 5 | 2 of 3 | 1 of 1 | 0 | 1.3 s |
| 2026-12-28 | 0.2.0 ¹ | Free | Built-in eggs | The same person, tablet | 10 of 10 | 6 of 11 | 2 of 2 | 0 | 1.4 s |
| 2026-12-29 | 0.2.0 ² | Scripted | Built-in eggs | Typed | 12 of 12 | 7 of 7 | 2 of 2 | 0 | Not measured |
| 2026-12-29 | 0.2.0 ² | Scripted | Built-in eggs | Piper's voice, no microphone | 12 of 12 | 7 of 7 | 2 of 2 | 0 | 1.6 s |

¹ With a trial change, not released, that opens the page from another device over HTTPS.

² With [step 008](steps/008-recipe-from-mealie/spec.md) under way: recipes from Mealie, more ways to ask, and amounts said in words.

All nine quantity questions that failed were about butter: eight were heard as another word ("better", "button"), and one
was heard right but worded in a way the rules don't cover ("How much butter do I put in?").
