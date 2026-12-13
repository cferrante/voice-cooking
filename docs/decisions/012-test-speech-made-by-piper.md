# 012. Test speech made by Piper at test time, no recordings in the repo

Date: 2026-12-13

## Status

Accepted

## Decision

The automated speech-to-text tests feed it audio of each accepted command form that Piper
synthesizes when the tests run; no recorded speech is kept in the repo, and real voices are
checked by hand.

## Why

| Force | What it means here |
|---|---|
| A test per command form, kept in step | The forms live in the command rules ([decision 005](005-commands-matched-by-rules.md)); audio made from the same list covers a new form with no new recording |
| No one's voice in a public repo | A recording is personal data that would stay in git history; synthesized speech is no one's |
| Small, reproducible | No audio files to store; the same voice and text give the same audio on every run |
| Piper is already in the repo | It speaks the replies ([decision 010](010-local-speech-in-process.md)), so the tests add no download |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Coverage | One clear synthetic voice is easier to transcribe than real cooks in a kitchen: a pass in the tests doesn't prove real speech works. The manual check with a real voice (step 002, AC 3) covers that, and a miss found there becomes a test case |
| Test time | Synthesis and transcription per form on the CPU, measured in the step |

## Options rejected

| Option | Why it lost |
|---|---|
| Recordings of a real voice in the repo | Personal data in a repo meant to go public, files to re-record when a form changes |
| A public speech dataset | Doesn't hold these cooking commands; another download and licence |
| No speech test, text only | Leaves the step from audio to command untested until a manual check |

## Revisit when

- A command that passes the tests is misheard in a manual check with a real voice.
- Several cooks use the assistant and their recordings, given with consent, can be kept outside
  the repo.
