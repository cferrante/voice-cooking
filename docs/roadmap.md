# Roadmap

Where the work stands. Each milestone is an outcome; only the current one is broken into
steps. Each step has a folder in [steps/](steps/) holding its plan and, when it builds
something, the spec approved before any code. This page and the step folders must agree; review checks them.

## Milestones

| # | Milestone | Outcome | Status |
|---|---|---|---|
| M1 | Smaller MVP | A person can cook one simple recipe start to finish by voice: one recipe built in, four commands ("next", "back", "repeat", "how much X?") and one to start a timer, one timer, a plain page showing the current step, and every turn logged | In progress |
| M2 | Version 1 | One cook, one recipe, in the browser. Everything else waits. The cook picks a recipe from Mealie or imports one from a web address, starts by voice, moves through the steps by voice ("next", "go back", "repeat that", "what step am I on?"), gets quantities only from the recipe, runs several named timers, sees the current step, ingredients and timers on a screen kept in sync with the voice, can interrupt, and hears a clear "I'm not sure" when the recipe doesn't say. A new person sets it up with one command and is cooking within 15 minutes | Not started |

## Steps

| Step | Milestone | Title | Status |
|---|---|---|---|
| 001 | M1 | [Cooking session in text mode](steps/001-text-session/) | Done |
| 002 | M1 | [Voice loop](steps/002-voice-loop/) | Done |
| 003 | M1 | [One timer and the step page](steps/003-timer-and-step-page/) | In progress |

## Next

- None until step 003 shows whether M1 runs end to end by voice.

Nothing beyond M1 is broken into steps until M1 runs end to end by voice.

