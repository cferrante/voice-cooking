# Changelog

What changed for someone running the assistant, newest version first. The layout is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/).

<!-- One line an entry, under Added, Changed, Deprecated, Removed, Fixed or Security: the area in
bold, what is different for the person running it, and the pull request. Work they wouldn't
notice (refactors, tests, notes) stays out; the git log has it. -->

## [Unreleased]

### Changed

- **Setup:** `make` refuses to run when `make` is older than 3.82 or `bash` older than 5, and gives the
  command that installs a newer one on a Mac
  ([#8](https://github.com/cferrante/voice-cooking/pull/8))

### Fixed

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
