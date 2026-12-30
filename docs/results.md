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
| Timers | 100% | M3 | Timers announced within a second of their end or, if another timer was being announced or someone was speaking, within a second of when that stops |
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
| 2026-12-29 | 0.2.0 ² | Scripted | Built-in eggs | Typed | 12 of 12 | 7 of 7 | 2 of 2 | 0 | Not measured |
| 2026-12-29 | 0.2.0 ² | Scripted | Built-in eggs | Piper's voice, no microphone | 12 of 12 | 7 of 7 | 2 of 2 | 0 | 1.5 s |
| 2026-12-30 | 0.3.0 ³ | Scripted | Built-in eggs | Typed | 15 of 15 | 7 of 7 | 4 of 4 | 0 | Not measured |
| 2026-12-30 | 0.3.0 ³ | Scripted | Built-in eggs | Piper's voice, no microphone | 15 of 15 | 7 of 7 | 4 of 4 | 0 | 1.5 s |
| 2026-12-29 | 0.2.0 ² | Read aloud | Parmesan white bean soup, from Mealie | One person, one computer | 9 of 12 | 6 of 9 | 2 of 2 | 0 | 1.5 s |

¹ With a trial change, not released, that opens the page from another device over HTTPS.

² With [step 008](steps/008-recipe-from-mealie/spec.md) under way: recipes from Mealie, more ways to ask, and amounts said in words.

³ With [step 009](steps/009-several-named-timers/spec.md) under way: several timers. The conversation is longer from here on, with two
timers at once, one of them stopped, and questions about them, so its counts can't be compared with the rows above.

In the first three runs, all nine quantity questions that failed were about butter: eight were heard as another word
("better", "button"), and one was heard right but worded in a way the rules don't cover ("How much butter do I put in?").

In the run read aloud, the misses had two causes:

| Missed | Cause |
|---|---|
| "Next", three times, said while a long step was being read | The microphone picked up the voice in pieces, each too short to count as speech. The fourth try was heard. With nothing playing, every line was heard the first time |
| "How much thyme?", three times | "Thyme" and "time" sound the same, and the speech model wrote "time" each time. A known limit for now |

## Recipes checked

What the assistant makes of real recipes imported into Mealie, one row a recipe, newest last. The check plays a whole
session: every step, a timer on each, and a question about each ingredient.
[When and how to run it](../CONTRIBUTING.md#measuring) is in the contributing guide. The text of a recipe belongs to its
website, so only the counts are here.

Every step and ingredient has to load, with no made-up reply. The other columns show what a cook could trip over.

| Recipe | Date | Version | Website | Steps loaded | Ingredients loaded | Asked for, own line given | Lines with an amount it can't say | Times the timer can't use | Made-up replies |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-29 | 0.2.0 ² | seriouseats.com | 5 of 5 | 14 of 14 | 14 of 14 | 0 | 0 | 0 |
| 2 | 2026-12-29 | 0.2.0 ² | cooking.nytimes.com | 5 of 5 | 10 of 10 | 10 of 10 | 0 | 0 | 0 |
| 3 | 2026-12-29 | 0.2.0 ² | americastestkitchen.com | 13 of 13 | 17 of 17 | 17 of 17 | 0 | 0 | 0 |
| 4 | 2026-12-29 | 0.2.0 ² | cooking.nytimes.com | 4 of 4 | 9 of 9 | 9 of 9 | 0 | 0 | 0 |
| 5 | 2026-12-29 | 0.2.0 ² | budgetbytes.com | 9 of 9 | 17 of 17 | 16 of 17 | 17 | 2 | 0 |
| 6 | 2026-12-29 | 0.2.0 ² | budgetbytes.com | 4 of 4 | 7 of 7 | 7 of 7 | 7 | 0 | 0 |
| 7 | 2026-12-29 | 0.2.0 ² | epicurious.com | 6 of 6 | 12 of 12 | 12 of 12 | 0 | 0 | 0 |
| 8 | 2026-12-29 | 0.2.0 ² | epicurious.com | 4 of 4 | 14 of 14 | 14 of 14 | 0 | 0 | 0 |
| 9 | 2026-12-29 | 0.2.0 ² | damndelicious.net | 8 of 8 | 10 of 10 | 10 of 10 | 0 | 0 | 0 |
| 10 | 2026-12-29 | 0.2.0 ² | damndelicious.net | 5 of 5 | 8 of 8 | 8 of 8 | 0 | 0 | 0 |
| 11 | 2026-12-29 | 0.2.0 ² | allrecipes.com | 8 of 8 | 14 of 14 | 14 of 14 | 0 | 0 | 0 |
| 12 | 2026-12-29 | 0.2.0 ² | allrecipes.com | 3 of 3 | 11 of 11 | 11 of 11 | 0 | 0 | 0 |

The 12 recipes were checked twice that day, and the rows are from the second run. Before it, the check was made stricter,
and recipes 1 and 9 were corrected in Mealie: each had an ingredient line with an amount and no food, so there was nothing
to ask for. In the first run, those two rows had 13 of 14 and 9 of 10 under "Asked for"; the other counts were the same.

Note, 2026-12-30: why these aren't Mealie's sample recipes.

| Recipes | Chosen for | Can someone else repeat the check? |
|---|---|---|
| 1 to 12, above | [Step 008](steps/008-recipe-from-mealie/spec.md) had to show that recipes from at least five websites work. These came from seven | No: some were edited in Mealie before the check, and only the website is recorded |
| The [sample recipes](../CONTRIBUTING.md#the-sample-recipes), from step 009 on | Being public and at a fixed version, so that a later count can be compared with an earlier one | Yes |

The edits were parsed ingredients, split steps and cleaned-up text, and which recipes had them wasn't recorded. So the counts
above are for the recipes as Mealie held them that day. An untouched import may do worse, mostly under "Asked for" and "Times
the timer can't use". The sample recipes are never edited. The two sets hold different recipes, so their counts can't be
compared with each other.

Some counts above show a fault:

| Column | Recipes | What happens |
|---|---|---|
| Asked for, own line given | 5 | The name in Mealie starts with "can", which sounds like the start of another question. "Diced tomatoes" finds it |
| Lines with an amount it can't say | 5 and 6 | Every ingredient has a price, and "$2.57" is said "dollar two point five seven" |
| Times the timer can't use | 5 | "A couple minutes" and "about ten minutes" start no timer, since the time is in words |

These are known limits for now. M3 on [the roadmap](roadmap.md) decides which of them to fix.
