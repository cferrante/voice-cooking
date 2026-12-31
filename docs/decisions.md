# Decisions

The parts of the system, the ten decisions that shape it most, and every decision record.
Each choice between real options has its own architecture decision record (ADR) in
[decisions/](decisions/), written from [the template](decisions/000-template.md) with the spec of
the step that needs it.

## Architecture

```mermaid
%% One box per part, top to bottom; parts outside the system are dashed. Update this diagram
%% in the same commit as a decision that adds a part or changes how data flows.
flowchart TB
  cook([Home cook]) <-->|types, reads| session[Cooking session]
  cook <-->|speaks, hears| page[Browser page]
  page <-->|audio, level, step and timer| agent[Voice agent]
  agent <-->|command, reply| session
  models[(Speech models)] -->|loaded| agent
  session -->|typed turns| log[(Turn log)]
  agent -->|voice turns| log
  mealie[/Mealie/]:::outside -->|one recipe from shared link| session
  classDef outside stroke-dasharray: 5 5
```

A home cook types a command, or says it to a page in the browser. The page streams the audio over a
WebSocket, a connection that stays open both ways, on the
[loopback address](glossary.md#loopback-address) only, to the voice agent. The agent is one process
on the same machine, which turns speech into text with the speech models `./cook` or
`make setup` installs, loaded once, and passes it to the cooking session. The session matches the
command, moves through the recipe and replies; the agent speaks the reply back through the page.
Every turn is appended to the turn log: typed turns by text mode, spoken ones by the agent. The
session also holds the timers, one for each step at most, started by the cook and given the time by
text mode or the agent. The agent announces each end and keeps the page's current step and time left
in step with what the cook hears. With no link, a session uses the recipe built into the program. To use one from
Mealie, the cook shares it there and gives the link to the start command, or to text mode. The recipe is
read once, through Mealie's API, before the session starts. The start command hands it to the agent,
which never asks Mealie and never holds the link.

## Top ten

The decisions a new reader most needs, most important first. Each links its record.

| # | Decision | Why | Cost | Record |
|---|---|---|---|---|
| 1 | Build on Mealie, as a separate add-on that uses its API | Real recipes cooks already keep, with no change to Mealie | None; a Mealie instance from the second milestone | [001](decisions/001-build-on-mealie.md) |
| 2 | Commands matched by fixed rules, with no language model | No made-up answers; one step per command; testable and free | Words outside the table get a fixed reply or, by voice, mostly silence | [005](decisions/005-commands-matched-by-rules.md) |
| 3 | Pipecat, a framework for voice agents, in one process; audio over a WebSocket | One process, one port; interruptions and end of speech provided; all licences open | None; about 182 MB of packages; [echo cancellation](glossary.md#echo-cancellation) tested before the step was built | [016](decisions/016-pipecat-over-websocket.md) |
| 4 | Local speech inside the agent: faster-whisper (speech to text) and Piper (text to speech) | No account, no network at run time, no extra services | None in money; Piper is GPL-3.0; onnxruntime, which runs the models, sends usage data unless that is turned off before its import ([021](decisions/021-onnxruntime-telemetry-off.md)) | [010](decisions/010-local-speech-in-process.md) |
| 5 | A session core with no input or output | Text and voice use the same core; deterministic tests | Edges pass time and streams in | [006](decisions/006-session-core-without-io.md) |
| 6 | Voice parts behind this repo's own interfaces | The code for any speech engine or framework is in one file; the tests carry over | Two thin glue classes; tests that every engine behaves the same, and that no other file imports one | [017](decisions/017-voice-parts-behind-own-interfaces.md) |
| 7 | Python for the cooking session core | Runs in the voice agent's process; no second service | None; Python tooling in the checks | [003](decisions/003-python-session-core.md) |
| 8 | The turn log as JSON Lines in one file | The log is the test data; append-only, no service | A few hundred bytes a turn | [008](decisions/008-turn-log-json-lines.md) |
| 9 | By voice, only a command interrupts a reply; besides commands, only a question that fixed rules accept is answered | Background speech never cuts a reply short and is almost never answered | Some questions still get silence, and some background ones get a reply | [019](decisions/019-voice-answers-commands-only.md), [028](decisions/028-questions-answered-by-rule-and-wait.md) |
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
| 009 | LiveKit, self-hosted and run natively | Superseded by 016 | [009](decisions/009-livekit-native.md) |
| 010 | Local speech inside the agent: faster-whisper and Piper | Accepted | [010](decisions/010-local-speech-in-process.md) |
| 011 | A fresh LiveKit key pair per start, held only in the environment | Superseded by 016 | [011](decisions/011-livekit-keys-per-start.md) |
| 012 | Test speech made by Piper at test time, no recordings in the repo | Accepted | [012](decisions/012-test-speech-made-by-piper.md) |
| 013 | Speech models pinned as mise tools, installed by setup | Accepted | [013](decisions/013-models-pinned-as-mise-tools.md) |
| 014 | Voice control commands in Python | Accepted | [014](decisions/014-voice-control-in-python.md) |
| 015 | Tests that load a speech model run in the full check only | Accepted | [015](decisions/015-model-tests-in-full-check.md) |
| 016 | Pipecat in one process, audio over a WebSocket | Accepted | [016](decisions/016-pipecat-over-websocket.md) |
| 017 | Voice parts behind this repo's own interfaces | Accepted | [017](decisions/017-voice-parts-behind-own-interfaces.md) |
| 018 | The agent's web server: FastAPI and uvicorn, at Mealie's versions | Accepted | [018](decisions/018-web-server-fastapi-uvicorn.md) |
| 019 | By voice, only a command gets a reply or interrupts one | Accepted | [019](decisions/019-voice-answers-commands-only.md) |
| 020 | CI caches the pinned tools and models, saved from main only; zizmor audits the workflows | Accepted; cache superseded by 022 | [020](decisions/020-ci-cache-and-workflow-audit.md) |
| 021 | The voice agent turns off onnxruntime's telemetry before anything imports it | Accepted | [021](decisions/021-onnxruntime-telemetry-off.md) |
| 022 | CI keeps no cache: make setup installs every tool from mise.lock on each run | Accepted | [022](decisions/022-ci-keeps-no-cache.md) |
| 023 | A timer's length read from the step's text by fixed rules | Accepted | [023](decisions/023-timer-length-from-step-text.md) |
| 024 | The cook starts the one timer with a command | Accepted | [024](decisions/024-timer-started-by-command.md) |
| 025 | The timer lives in the session core, with the time passed in | Accepted | [025](decisions/025-timer-in-core-time-passed-in.md) |
| 026 | actionlint stays the workflow linter, named by its source | Accepted | [026](decisions/026-actionlint-named-by-source.md) |
| 027 | Mealie's writing style for commits, pull requests and comments, adopted now | Accepted | [027](decisions/027-mealies-writing-style-now.md) |
| 028 | Fixed rules decide which questions get a reply, and that reply waits its turn | Accepted | [028](decisions/028-questions-answered-by-rule-and-wait.md) |
| 029 | The agent measures the microphone's level, with voice detection's own measure | Accepted | [029](decisions/029-agent-measures-microphone-level.md) |
| 030 | Voice detection's volume limit is set by a reading from a real microphone | Accepted | [030](decisions/030-volume-limit-from-real-microphone.md) |
| 031 | The browser's automatic volume stays on | Accepted | [031](decisions/031-browser-automatic-volume-stays-on.md) |
| 032 | One command, `./cook`, installs and starts the assistant | Accepted | [032](decisions/032-one-command-to-install-and-start.md) |
| 033 | The repo holds mise's own install script | Accepted | [033](decisions/033-mise-installed-by-its-own-script.md) |
| 034 | A Mac check runs beside the Linux one | Accepted | [034](decisions/034-mac-check-beside-linux.md) |
| 035 | A recipe comes from a link that the cook shares in Mealie | Accepted | [035](decisions/035-recipe-from-shared-link.md) |
| 036 | The recipe is read once, before the session starts | Accepted | [036](decisions/036-recipe-read-once-at-start.md) |
| 037 | An ingredient is found by whole words in its line, and every match is read out | Accepted | [037](decisions/037-ingredients-found-in-their-lines.md) |
| 038 | Quantity questions are accepted in ten fixed forms | Accepted | [038](decisions/038-quantity-questions-in-fixed-forms.md) |
| 039 | The recipe's ingredients are a hint to the speech model | Accepted | [039](decisions/039-ingredient-names-as-speech-hint.md) |
| 040 | Amounts are spoken in words, and never rounded | Accepted | [040](decisions/040-amounts-spoken-in-words.md) |
| 041 | Merges don't wait for a Mac | Accepted | [041](decisions/041-merges-dont-wait-for-a-mac.md) |
| 042 | Each step has its own timer, named by its step | Accepted | [042](decisions/042-timer-for-each-step.md) |
| 043 | Timers that end together are announced one after the other | Accepted | [043](decisions/043-timer-ends-wait-their-turn.md) |
| 044 | Fixed phrases check and stop timers, and an unclear "stop" changes nothing | Accepted | [044](decisions/044-timers-checked-and-stopped-by-phrase.md) |
| 045 | A step's first time is the one timed, and fractions are read | Accepted | [045](decisions/045-one-timer-per-step-fractions-read.md) |
| 046 | The assistant works in English only | Accepted | [046](decisions/046-english-only.md) |
| 047 | Speech counts after 0.064 seconds | Accepted | [047](decisions/047-speech-counts-after-two-readings.md) |
| 048 | The cook says when they use earphones | Accepted | [048](decisions/048-a-choice-for-earphones.md) |
