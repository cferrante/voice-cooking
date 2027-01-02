# Roadmap

Where the work stands. Each milestone is an outcome; only the current one is broken into
steps. Each step has a folder in [steps/](steps/) holding its plan and, when it builds
something, the spec approved before any code. This page and the step folders must agree; review checks them.

## Milestones

| # | Milestone | In one line | Status |
|---|---|---|---|
| M1 | [Smaller MVP](#m1-smaller-mvp) | One built-in recipe, cooked by voice | Done |
| M2 | [Recipes from Mealie](#m2-recipes-from-mealie) | Any recipe from Mealie, cooked by voice | Done |
| M3 | [Measured on real recipes](#m3-measured-on-real-recipes) | It meets its targets on 15 to 20 recipes | Not started |
| M4 | [Cooked with by real people](#m4-cooked-with-by-real-people) | A recipe opens from Mealie with one press, and five people each cook a meal | Not started |
| M5 | [Offered to Mealie](#m5-offered-to-mealie) | Its maintainers have the results and a proposal | Not started |

### M1. Smaller MVP

A person can cook one simple recipe start to finish by voice:

- one recipe, built in
- four commands ("next", "back", "repeat", "how much X?") and one to start a timer
- one timer
- a plain page showing the current step
- every turn logged

### M2. Recipes from Mealie

One cook, one recipe, in the browser. Everything else waits. The cook can:

- pick a recipe from Mealie by its shared link, including one Mealie imported from a web address
- start by voice, and move through the steps by voice ("next", "go back", "repeat that", "what step am I on?")
- get quantities only from the recipe, and hear a clear "I'm not sure" when the recipe doesn't say
- run several named timers
- see the current step, ingredients and timers on a screen kept in sync with the voice
- interruptions: the cook can cut the assistant off mid-sentence

A new person sets it up with one command and is cooking within 15 minutes.

Tried on 2027-01-02, on Linux with the built-in recipe: a person who had never used a terminal was cooking after 3 minutes.
They had the README, and were told one thing it didn't say then: copy its commands and paste them into the terminal.

### M3. Measured on real recipes

On 15 to 20 recipes from different sites:

- the assistant meets its [targets](results.md#targets): the right step 98% of the time, the right quantity 95%, every
  timer on time, no made-up answers, and replies in under 2 seconds, or 3 when a local language model is needed
- at least 70% of questions in the cook's own words are understood: a language model proposes the action, and code still
  decides. The same questions are measured with the model on and off
- the language model is optional: off unless turned on, never installed with the assistant or its development tools, and
  chosen in the settings, local or hosted
- the speech model is a setting, chosen by these results
- the results are published, failures included

### M4. Cooked with by real people

- A recipe opens from Mealie ready to cook, with one press: no link to copy, and nothing to type in a terminal.
- The page can be read from across a kitchen, and shows whether the assistant is listening, speaking or can't hear.
- Five people each cook a meal, and at least four of them finish using only their voice.
- The three worst problems they meet are fixed, and version 1.0.0 is released: real cooks have used it by then.

### M5. Offered to Mealie

- Mealie's maintainers have the results and a proposal for the smallest useful integration.
- Their answer is recorded.

## Steps

| Step | Milestone | Title | Status |
|---|---|---|---|
| 001 | M1 | [Cooking session in text mode](steps/001-text-session/) | Done |
| 002 | M1 | [Voice loop](steps/002-voice-loop/) | Done |
| 003 | M1 | [One timer and the step page](steps/003-timer-and-step-page/) | Done |
| 004 | M2 | [Shared build and contribution files](steps/004-shared-files/) | Done |
| 005 | M2 | [Truthful replies](steps/005-truthful-replies/) | Done |
| 006 | M2 | [A microphone that isn't heard](steps/006-microphone-not-heard/) | Done |
| 007 | M2 | [Running on a Mac](steps/007-running-on-a-mac/) | Done |
| 008 | M2 | [A recipe from Mealie](steps/008-recipe-from-mealie/) | Done |
| 009 | M2 | [Several named timers](steps/009-several-named-timers/) | Done |
| 010 | M2 | [Commands heard over a reply](steps/010-commands-heard-over-a-reply/) | Done |

## Next

M3 starts with:

1. **Measured by voice on new recipes:** a spoken conversation is run on each of 15 to 20 recipes that the assistant
   hasn't been checked on, and every miss is published.
2. **Questions in the cook's own words:** a language model proposes what was meant, code decides, and no answer is made
   up. The model is measured on questions that it wasn't adjusted for.

The rest of M3 is broken into steps as these finish.
