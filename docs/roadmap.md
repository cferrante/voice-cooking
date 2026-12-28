# Roadmap

Where the work stands. Each milestone is an outcome; only the current one is broken into
steps. Each step has a folder in [steps/](steps/) holding its plan and, when it builds
something, the spec approved before any code. This page and the step folders must agree; review checks them.

## Milestones

| # | Milestone | In one line | Status |
|---|---|---|---|
| M1 | [Smaller MVP](#m1-smaller-mvp) | One built-in recipe, cooked by voice | Done |
| M2 | [Recipes from Mealie](#m2-recipes-from-mealie) | Any recipe from Mealie, cooked by voice | In progress |
| M3 | [Measured on real recipes](#m3-measured-on-real-recipes) | It meets its targets on 15 to 20 recipes | Not started |
| M4 | [Cooked with by real people](#m4-cooked-with-by-real-people) | Five people each cook a meal | Not started |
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

- pick a recipe from Mealie, including one Mealie imported from a web address
- start by voice, and move through the steps by voice ("next", "go back", "repeat that", "what step am I on?")
- get quantities only from the recipe, and hear a clear "I'm not sure" when the recipe doesn't say
- run several named timers
- see the current step, ingredients and timers on a screen kept in sync with the voice
- interrupt

A new person sets it up with one command and is cooking within 15 minutes.

### M3. Measured on real recipes

On 15 to 20 recipes from different sites:

- the assistant meets its [targets](results.md#targets): the right step 98% of the time, the right quantity 95%, every
  timer on time, no made-up answers, and replies in under 2 seconds
- a question in the cook's own words is understood: a language model may propose the action, and code still decides
- the speech model is a setting, chosen by these results
- the results are published, failures included, and version 1.0.0 is released

### M4. Cooked with by real people

- Five people each cook a meal, and at least four of them finish using only their voice.
- The three worst problems they meet are fixed.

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

## Next

- **A recipe from Mealie:** the cook picks one of their own recipes from Mealie and cooks it by voice, and a question
  about any of its ingredients is heard and answered, "butter" included.
- **Several named timers:** timers for different steps run at once, each says its name when it ends, and the screen
  shows the current step, the ingredients and every running timer.

M1 ran end to end by voice in step 003. The rest of M2 is broken into steps as these finish.
