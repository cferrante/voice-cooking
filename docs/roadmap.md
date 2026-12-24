# Roadmap

Where the work stands. Each milestone is an outcome; only the current one is broken into
steps. Each step has a folder in [steps/](steps/) holding its plan and, when it builds
something, the spec approved before any code. This page and the step folders must agree; review checks them.

## Milestones

| # | Milestone | Outcome | Status |
|---|---|---|---|
| M1 | Smaller MVP | A person can cook one simple recipe start to finish by voice: one recipe built in, four commands ("next", "back", "repeat", "how much X?") and one to start a timer, one timer, a plain page showing the current step, and every turn logged | Done |
| M2 | Version 1 | One cook, one recipe, in the browser. Everything else waits. The cook picks a recipe from Mealie or imports one from a web address, starts by voice, moves through the steps by voice ("next", "go back", "repeat that", "what step am I on?"), gets quantities only from the recipe, runs several named timers, sees the current step, ingredients and timers on a screen kept in sync with the voice, can interrupt, and hears a clear "I'm not sure" when the recipe doesn't say. A new person sets it up with one command and is cooking within 15 minutes | In progress |

## Steps

| Step | Milestone | Title | Status |
|---|---|---|---|
| 001 | M1 | [Cooking session in text mode](steps/001-text-session/) | Done |
| 002 | M1 | [Voice loop](steps/002-voice-loop/) | Done |
| 003 | M1 | [One timer and the step page](steps/003-timer-and-step-page/) | Done |
| 004 | M2 | [Shared build and contribution files](steps/004-shared-files/) | Done |
| 005 | M2 | [Truthful replies](steps/005-truthful-replies/) | In progress |

## Next

- A microphone that isn't heard: a cook whose microphone is silent or too quiet can see that on the
  page, and what to check, before saying a command.
- Running on a Mac: a new person with an Apple-chip Mac installs one tool and runs one command,
  which says how much it will download before it starts. Linux works the same way.

M1 ran end to end by voice in step 003. The rest of M2 is broken into steps as these finish.
