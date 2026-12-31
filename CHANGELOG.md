# Changelog

What changed for someone running the assistant, newest version first. The layout is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/).

<!-- One line an entry, under Added, Changed, Deprecated, Removed, Fixed or Security: the area in
bold, what is different for the person running it, and the pull request. Work they wouldn't
notice (refactors, tests, notes) stays out; the git log has it. -->

## [Unreleased]

## [0.4.0] - 2026-12-31

A cook can run a timer for each step at once, and is heard the first time more often when speaking over a reply.

### Added

- **Timers:** each step can have a timer of its own, and any number can run at once. Each end is announced with its step, one
  after the other
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))
- **Timers:** "how long is left?" tells how long every timer has left, and "stop the timer" or "stop the step 3 timer" stops
  one
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))
- **Timers:** fractions are read, such as "1½ hours" and "1 to 1 ½ hours"
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))
- **Steps:** "what step am I on?" gives the step's number
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))
- **Page:** the recipe's name, its ingredients, and each timer, running or done, with the recipe's sentence that it came from
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))
- **Page:** a box, "I'm using earphones", so that the first words of a session aren't lost with them. The browser remembers it
  ([#18](https://github.com/cferrante/voice-cooking/pull/18))
- **Page:** a warning when the box is ticked and the assistant hears itself through speakers
  ([#18](https://github.com/cferrante/voice-cooking/pull/18))
- **Agent's log:** whether echo cancellation is on, and how long a reply took to stop after a command
  ([#18](https://github.com/cferrante/voice-cooking/pull/18))
- **Turn log:** the new actions `which_step`, `timer_left`, `timer_stop` and `timer_not_stopped`
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))

### Changed

- **Timers:** when a step gives several times, the reply says that only the first is timed
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))
- **Timers:** a timer that ends while you are speaking waits until you finish, for 5 seconds at most
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))
- **Page:** every problem with the microphone is shown in a colored box
  ([#18](https://github.com/cferrante/voice-cooking/pull/18))
- **Page:** after **Stop** or a lost connection, the timers leave the page, which says that they have ended
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))

### Fixed

- **Voice:** short commands said over a reply, such as "back", are heard more often
  ([#18](https://github.com/cferrante/voice-cooking/pull/18))
- **Timers:** a time written with the special fraction slash, such as "1⁄2 hour", is read right. It started a 2-hour timer
  ([#17](https://github.com/cferrante/voice-cooking/pull/17))

## [0.3.0] - 2026-12-29

The assistant follows any recipe that a cook shares from Mealie. Still one cook, one recipe and one timer at a time.

### Added

- **Recipes:** `./cook "<link>"` starts the assistant on any recipe shared from Mealie. `--recipe "<link>"` does the same in
  text mode. [The guide](docs/mealie.md) goes from no Mealie to cooking one of its recipes
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))
- **Quantities:** "how many" works like "how much", and both can end in "do I use", "do I add" or "do I put in"
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))
- **Quantities:** when several ingredients match, such as two kinds of onion, each line is read out
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))
- **Turn log:** each line names the recipe, in the new field `recipe`
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))

### Changed

- **Quantities:** the reply starts with "The ingredient list says:", since a step may use only part of the amount
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))
- **Amounts:** fractions, decimals, ranges and short units are spoken as a person says them: "1/2 tsp" is "half a
  teaspoon". The page still shows the recipe's own text
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))

### Fixed

- **Hearing:** ingredients are heard right more often. "How much butter?" was often heard as "how much better?"
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))
- **Speaking:** the first sound of a sentence is no longer lost. "Spray" could sound like "pray"
  ([#14](https://github.com/cferrante/voice-cooking/pull/14))

## [0.2.0] - 2026-12-27

One command installs and starts the assistant, on Linux or on a Mac with an Apple chip. Still one cook and one
built-in recipe.

### Added

- **Setup:** `./cook` installs the assistant and starts it, with nothing to install first. It shows the size of
  each download and asks. `./cook stop` stops the assistant
  ([#11](https://github.com/cferrante/voice-cooking/pull/11))
- **Mac:** the assistant can be installed on a Mac with an Apple chip
  ([#11](https://github.com/cferrante/voice-cooking/pull/11))
- **Questions:** many questions the assistant can't answer now get "I didn't understand that question.", by
  voice too, where there was silence. Some still get none, such as "How hot should the pan be?" By voice,
  the reply waits until the one playing ends
  ([#9](https://github.com/cferrante/voice-cooking/pull/9))
- **Microphone:** the page names the microphone in use and shows its level, with the mark a voice must stay
  past to be heard ([#10](https://github.com/cferrante/voice-cooking/pull/10))
- **Microphone:** the page says when it hears nothing, when speech is too quiet, and when the microphone is
  disconnected, with what to check
  ([#10](https://github.com/cferrante/voice-cooking/pull/10))
- **Page:** the list of what was heard tells a question from a command and from other speech
  ([#9](https://github.com/cferrante/voice-cooking/pull/9))

### Changed

- **Turn log:** the action `not_in_recipe` is replaced by `not_found` and `not_understood`
  ([#9](https://github.com/cferrante/voice-cooking/pull/9))
- **Background speech:** by voice, a longer "how much" that names no listed ingredient, such as "How much
  does it cost?", gets no reply ([#9](https://github.com/cferrante/voice-cooking/pull/9))
- **Setup:** `make` refuses to run when `make` is older than 3.82 or `bash` older than 5, and gives the
  command that installs a newer one on a Mac
  ([#8](https://github.com/cferrante/voice-cooking/pull/8))

### Fixed

- **Stopping:** `stop` and `status` find the assistant on a Mac. Before, they said "not running" while it ran
  ([#11](https://github.com/cferrante/voice-cooking/pull/11))
- **Stopping:** `stop` no longer ends another program whose command holds the words "voice" and "serve"
  ([#11](https://github.com/cferrante/voice-cooking/pull/11))
- **Status:** `status` finds the assistant on the port it was started on, even when `VOICE_PORT` has changed since
  ([#11](https://github.com/cferrante/voice-cooking/pull/11))
- **Starting:** the assistant starts on a computer that uses a web proxy. Before, it said that it didn't start
  ([#11](https://github.com/cferrante/voice-cooking/pull/11))
- **Quantities:** "How much butter do I put in?" now gets "I didn't understand that question." Before, it got
  "The recipe doesn't say how much of that.", which was false. "How much butter?" gets the amount, as before
  ([#9](https://github.com/cferrante/voice-cooking/pull/9))
- **Timer:** its end is announced at once, even if it comes while speech is being turned into text
  ([#9](https://github.com/cferrante/voice-cooking/pull/9))
- **Setup:** `make setup` no longer prints a deprecation warning
  ([#8](https://github.com/cferrante/voice-cooking/pull/8))

## [0.1.0] - 2026-12-14

The first version: one cook, one built-in recipe, soft scrambled eggs, on one Linux machine.

### Added

- **Cooking session:** follow the recipe by typing "next", "back" and "repeat", and ask "how much
  butter?" ([#1](https://github.com/cferrante/voice-cooking/pull/1))
- **Turn log:** every turn is kept as one JSON line in a file on the same machine
  ([#1](https://github.com/cferrante/voice-cooking/pull/1))
- **Voice:** the same session by voice, on a page in Chrome or Edge, with the speech models running on
  the same machine ([#4](https://github.com/cferrante/voice-cooking/pull/4))
- **Background speech:** by voice, only a command gets a reply or stops one
  ([#4](https://github.com/cferrante/voice-cooking/pull/4))
- **Timer:** "start the timer" times the current step by the recipe's own words, and its end is
  announced ([#7](https://github.com/cferrante/voice-cooking/pull/7))
- **Step on the page:** the page shows the current step and the timer's time left
  ([#7](https://github.com/cferrante/voice-cooking/pull/7))
