# Decisions

The parts of the system, the ten decisions that shape it most, and every decision record.
Each choice between real options has its own record in [decisions/](decisions/), written from
[the template](decisions/000-template.md) with the spec of the step that needs it.

## Architecture

```mermaid
%% One box per part, top to bottom; parts outside the system are dashed. Update this diagram
%% in the same commit as a decision that adds a part or changes how data flows.
flowchart TB
  cook([Home cook]) -->|typed command| session[Cooking session]
  session -->|reply| cook
  session -->|one line per turn| log[(Turn log)]
  mealie[/Mealie, from the second milestone/]:::outside -.->|recipe, through its API| session
  classDef outside stroke-dasharray: 5 5
```

A home cook types a command; the cooking session matches it, moves through the recipe,
replies, and appends the turn to the turn log. The first milestone uses one recipe built into
the program; Mealie supplies recipes from the second. In step 002, voice joins: a browser
page and a voice agent meet in a LiveKit room on the same machine, and the agent turns speech
into the same commands text mode reads.

## Top ten

The decisions a new reader most needs, most important first. Each links its record.

| # | Decision | Why | Cost | Record |
|---|---|---|---|---|
| 1 | Build on Mealie, as a separate add-on that uses its API | Real recipes cooks already keep, with no change to Mealie | None; a Mealie instance from the second milestone | [001](decisions/001-build-on-mealie.md) |
| 2 | Commands matched by fixed rules, with no language model | No made-up answers; one step per command; testable and free | Words outside the table get "I can't do that yet." | [005](decisions/005-commands-matched-by-rules.md) |
| 3 | LiveKit, self-hosted and run natively | Browser audio, end of speech and interruptions, not rebuilt; no container | None; a 21 MB server and three ports | [009](decisions/009-livekit-native.md) |
| 4 | Local speech inside the agent: faster-whisper and Piper | No account, no network at run time, no extra services | None in money; about 303 MB of downloads; Piper is GPL-3.0 | [010](decisions/010-local-speech-in-process.md) |
| 5 | A session core with no input or output | Text and voice use the same core; deterministic tests | Edges pass time and streams in | [006](decisions/006-session-core-without-io.md) |
| 6 | Python for the cooking session core | Runs in the voice agent's process; no second service | None; Python tooling in the checks | [003](decisions/003-python-session-core.md) |
| 7 | A fresh LiveKit key pair per start, held only in the environment | No secret on disk or in output; the browser holds only a short-lived token | Open pages rejoin after a restart | [011](decisions/011-livekit-keys-per-start.md) |
| 8 | The turn log as JSON Lines in one file | The log is the test data; append-only, no service | A few hundred bytes a turn | [008](decisions/008-turn-log-json-lines.md) |
| 9 | One recipe built into the program for the first milestone | Voice first, with nothing to run | A recipe loader in the second milestone | [007](decisions/007-one-recipe-built-in.md) |
| 10 | Test speech made by Piper at test time, no recordings in the repo | No one's voice in git history; every command form tested by speech, no files to re-record | A synthetic voice is easier to transcribe than a real cook; a manual check with a real voice covers that | [012](decisions/012-test-speech-made-by-piper.md) |

## Appendix: every decision

Every record in number order, including those superseded.

| # | Decision | Status | Record |
|---|---|---|---|
| 001 | Build on Mealie, as a separate add-on that uses its API | Accepted | [001](decisions/001-build-on-mealie.md) |
| 002 | Mealie's conventions, each adopted when a step needs it | Accepted | [002](decisions/002-mealie-conventions-when-needed.md) |
| 003 | Python for the cooking session core | Accepted | [003](decisions/003-python-session-core.md) |
| 004 | Python tooling as Mealie runs it: uv, ruff, mypy and pytest | Accepted | [004](decisions/004-python-tooling-like-mealie.md) |
| 005 | Commands matched by fixed rules, with no language model | Accepted | [005](decisions/005-commands-matched-by-rules.md) |
| 006 | A session core with no input or output | Accepted | [006](decisions/006-session-core-without-io.md) |
| 007 | One recipe built into the program for the first milestone | Accepted | [007](decisions/007-one-recipe-built-in.md) |
| 008 | The turn log as JSON Lines in one file | Accepted | [008](decisions/008-turn-log-json-lines.md) |
| 009 | LiveKit, self-hosted and run natively | Accepted | [009](decisions/009-livekit-native.md) |
| 010 | Local speech inside the agent: faster-whisper and Piper | Accepted | [010](decisions/010-local-speech-in-process.md) |
| 011 | A fresh LiveKit key pair per start, held only in the environment | Accepted | [011](decisions/011-livekit-keys-per-start.md) |
| 012 | Test speech made by Piper at test time, no recordings in the repo | Accepted | [012](decisions/012-test-speech-made-by-piper.md) |
| 013 | Speech models pinned as mise tools, installed by setup | Accepted | [013](decisions/013-models-pinned-as-mise-tools.md) |
| 014 | Voice control commands in Python | Accepted | [014](decisions/014-voice-control-in-python.md) |
| 015 | Tests that load a speech model run in the full check only | Accepted | [015](decisions/015-model-tests-in-full-check.md) |
