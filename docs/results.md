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
| Questions in the cook's own words | 70% | M3 | Questions and commands that the fixed rules can't answer, understood as they were meant with a local language model. They are new to the model, and are counted only here, not under "Right step" or "Quantity" |
| Longest wait | Under 2 s | M3 | From the end of speech to the first sound of the reply, measured in the assistant, so without the trip to the browser |
| Longest wait with a local language model | Under 3 s | M3 | The same, for questions that the fixed rules can't answer, so that a model on the same computer is asked. Measured on an 8-core laptop. The model has 1 second to answer; after that, the question counts as not understood. A hosted model may be faster; its waits are published apart, once measured |
| Finished by voice alone | 4 of 5 cooks | M4 | Cooks who finish the meal and touch the screen only to start |

### Why a local language model is worth a longer wait

A trial on 2027-01-02 had 22 questions and commands in a cook's own words, and 12 sentences to leave alone, all said in a
synthetic voice. The fixed rules understood none of the 22. Two local models were tried on two computers.

Both understood about two thirds of the 22. **Llama also made a harmful mistake in every run: on "dinner will be ready in a
minute", it chose to stop the timer.** Granite never did.

On a laptop with nothing else running (Ubuntu 26.04, x86-64, 8 cores, 15 GB memory, no GPU):

| | `granite4:micro`, 4 runs | `llama3.2:3b`, 3 runs |
|---|---|---|
| Understood, of 22 | 15 | 15 |
| Understood within 1 second ¹ | 13 to 14 | 12 to 15 |
| Left alone, of 12 | 12 | 11 |
| Typical wait | 2.0 s | 1.9 to 2.0 s |
| Longest wait | 3.2 to 4.0 s | 2.4 to 4.0 s |

On a server rented for this test, which the assistant doesn't need (AWS `c8g.2xlarge`: Ubuntu 26.04, ARM Graviton4, 8 cores,
16 GB memory, no GPU):

| | `granite4:micro`, 2 runs | `llama3.2:3b`, 2 runs |
|---|---|---|
| Understood, of 22 | 14 | 15 |
| Understood within 1 second ¹ | 14 | 15 |
| Left alone, of 12 | 12 | 11 |
| Typical wait | 1.5 s | 1.5 s |
| Longest wait | 1.7 s | 1.7 s |

¹ The limit in the target, worked out from the timings. The waits are without it.

These sentences don't count towards the target, since the models' instructions were adjusted on them.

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
| 2026-12-30 | 0.3.0 ³ | Read aloud | Microwave sweet potatoes, a sample recipe | One person, one computer | 5 of 5 | 3 of 3 | 2 of 2 | 0 | 1.6 s |
| 2026-12-31 | 0.3.0 ⁴ | Scripted | Built-in eggs | Typed | 15 of 15 | 7 of 7 | 4 of 4 | 0 | Not measured |
| 2026-12-31 | 0.3.0 ⁴ | Scripted | Built-in eggs | Piper's voice, no microphone | 15 of 15 | 7 of 7 | 4 of 4 | 0 | 1.7 s |
| 2026-12-31 | 0.3.0 ⁴ | Read aloud | Microwave sweet potatoes, a sample recipe | One person, one computer, earphones | 5 of 5 | 3 of 3 | 2 of 2 | 0 | 1.8 s |

¹ With a trial change, not released, that opens the page from another device over HTTPS.

² With [step 008](steps/008-recipe-from-mealie/spec.md) under way: recipes from Mealie, more ways to ask, and amounts said in words.

³ With [step 009](steps/009-several-named-timers/spec.md) under way: several timers. The conversation is longer from here on, with two
timers at once, one of them stopped, and questions about them, so its counts can't be compared with the rows above.
The row in Piper's voice is one of five runs that day. All five gave the same counts, but one had a longest wait of 6.3 s, over
the target, while the computer was busy with other work. The three runs after it didn't repeat it, and the cause isn't proved.

In the first three runs, all nine quantity questions that failed were about butter: eight were heard as another word
("better", "button"), and one was heard right but worded in a way the rules don't cover ("How much butter do I put in?").

In the first run read aloud, the misses had two causes:

| Missed | Cause |
|---|---|
| "Next", three times, said while a long step was being read | The microphone picked up the voice in pieces, each too short to count as speech. The fourth try was heard. With nothing playing, every line was heard the first time |
| "How much thyme?", three times | "Thyme" and "time" sound the same, and the speech model wrote "time" each time. A known limit for now |

The second run read aloud had three timers at once, and each of its 14 lines was heard the first time. Its script says
to wait for each reply to end, so it doesn't show how well a command is heard over a reply.

The scripted run was repeated after the last fixes, on 2026-12-31. With a laptop on battery and other programs busy, four
runs in Piper's voice gave the same counts, but a longest wait of 2.3 to 2.4 s, over the target. Plugged in and with
less running, two more gave 1.5 s, the same as the version before the fixes.

The third run read aloud used the same script. Its first line was heard as "and start the timer", which isn't a command, and was said
again. The other 13 were heard the first time.

## Commands over a reply

How often a command said while the assistant is speaking is carried out on the first try, one row a run, newest last.
At least 4 of 5 are needed, or 16 of 20 for the ten commands said both ways. A television was used to simulate background noise.

| Date | Version | What was said | Voice and device | Television | Sound | "I'm using earphones" | Right the first time |
|---|---|---|---|---|---|---|---|
| 2026-12-31 | 0.3.0 ⁴ | "Next", 1.5 seconds into the first reply of five new sessions | One person, one computer | On | Earphones | Ticked | 5 of 5 |
| 2026-12-31 | 0.3.0 ⁴ | The same | The same | On | The laptop's speakers | Unticked | 3 of 5 |
| 2026-12-31 | 0.3.0 ⁴ | The same | The same | Off | The laptop's speakers | Unticked | 5 of 5 |
| 2026-12-31 | 0.3.0 ⁴ | Ten commands, five of them short, over long replies in one session | The same | Off | Earphones | Ticked | 10 of 10 |
| 2026-12-31 | 0.3.0 ⁴ | The same ten | The same | Off | The laptop's speakers | Unticked | 10 of 10 |

⁴ With [step 010](steps/010-commands-heard-over-a-reply/spec.md) under way: commands over a reply.

The two that failed were heard as "Okay." and "eggs.". A television with a laptop's speakers is a known limit for now. Five
sessions are few, so chance isn't ruled out as the cause. With earphones, the television never brought up the warning
that the assistant hears itself: at most 26% of the first 1.5 seconds was taken for speech, and the warning needs 50%.

In the two sessions of ten commands, the reply stopped 1.21 seconds after the end of a command (the median of 20), and
1.25 seconds at the longest. Of that, 0.8 seconds is the silence that marks the end of speech.

A television was also left on for 11 minutes, through the laptop's microphone, with the box unticked and nobody speaking to the assistant:

| Counted | Result |
|---|---|
| Times the start of speech was heard | 109 |
| Turned into words | 92 |
| Taken for a command | 0 |
| Got a reply | 2, both "I didn't understand that question.". At most 2 are allowed |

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

### The sample recipes

The 11 [sample recipes](../CONTRIBUTING.md#the-sample-recipes), as Mealie imported them, with nothing corrected. Anyone can repeat this check. Its
new column counts the steps that give several times, of which only the first gets a timer
([decision 042](decisions/042-timer-for-each-step.md)).

| Recipe | Date | Version | Website | Steps loaded | Ingredients loaded | Asked for, own line given | Lines with an amount it can't say | Times the timer can't use | Steps with several times | Made-up replies |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-30 | 0.3.0 ³ | bbc.co.uk | 4 of 4 | 19 of 19 | 18 of 19 | 4 | 0 | 2 | 0 |
| 2 | 2026-12-30 | 0.3.0 ³ | aspicyperspective.com | 2 of 2 | 11 of 11 | 11 of 11 | 0 | 0 | 0 | 0 |
| 3 | 2026-12-30 | 0.3.0 ³ | cookingforkeeps.com | 3 of 3 | 13 of 13 | 13 of 13 | 0 | 1 | 0 | 0 |
| 4 | 2026-12-30 | 0.3.0 ³ | bonappetit.com | 8 of 8 | 21 of 21 | 20 of 21 | 0 | 0 | 2 | 0 |
| 5 | 2026-12-30 | 0.3.0 ³ | deliaonline.com | 4 of 4 | 12 of 12 | 12 of 12 | 0 | 0 | 0 | 0 |
| 6 | 2026-12-30 | 0.3.0 ³ | kitchentreaty.com | 7 of 7 | 10 of 10 | 10 of 10 | 0 | 0 | 1 | 0 |
| 7 | 2026-12-30 | 0.3.0 ³ | thekitchenmagpie.com | 8 of 8 | 12 of 12 | 12 of 12 | 0 | 1 | 0 | 0 |
| 8 | 2026-12-30 | 0.3.0 ³ | lecremedelacrumb.com | 4 of 4 | 12 of 12 | 12 of 12 | 0 | 0 | 0 | 0 |
| 9 | 2026-12-30 | 0.3.0 ³ | cookingcarnival.com | 13 of 13 | 18 of 18 | 18 of 18 | 0 | 2 | 0 | 0 |
| 10 | 2026-12-30 | 0.3.0 ³ | browneyedbaker.com | 4 of 4 | 10 of 10 | 10 of 10 | 0 | 0 | 1 | 0 |
| 11 | 2026-12-30 | 0.3.0 ³ | eatingwell.com | 4 of 4 | 12 of 12 | 12 of 12 | 0 | 0 | 2 | 0 |
| All | | | 11 websites | 61 of 61 | 150 of 150 | 148 of 150 | 4 | 4 | 8 | 0 |

What is behind the counts:

| Column | Recipes | What happens |
|---|---|---|
| Asked for, own line given | 1 and 4 | The check asks with the last two words of the line's name, here "sweetcorn water" and "achiote seeds", which aren't together in the line |
| Lines with an amount it can't say | 1 | Two units, such as "100g/3½oz": the first is said right, and the second badly |
| Times the timer can't use | 3, 7 and 9 | One time is in words ("about five minutes"), and one is split by a word ("1 to 2 more minutes"). The other two give no number ("a few minutes"), so no timer could start |
| Steps with several times | 1, 4, 6, 10 and 11 | The assistant says that it times only the first. [The step can be split](mealie.md#a-step-with-several-times) in Mealie |
