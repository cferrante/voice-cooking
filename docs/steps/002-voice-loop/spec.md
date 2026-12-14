# Step 002: voice loop

## Status

Approved

Amended 2026-12-13 for [decision 016](../../decisions/016-pipecat-over-websocket.md), which replaces LiveKit
with Pipecat, and [decision 017](../../decisions/017-voice-parts-behind-own-interfaces.md), which puts each voice
library behind this repo's own interface. Criteria keep their numbers.

Amended 2026-12-13 for [decision 019](../../decisions/019-voice-answers-commands-only.md): by voice, only a
command gets a reply or interrupts one. Criterion 6 is reworded and 14 added.

## Outcome

A home cook speaks to the cooking session from a browser page and hears its replies. "next",
"back", "repeat" and "how much X?" work by voice through the same session core as text mode,
every voice turn is logged with its timings, and everything runs on one machine with no
account and no network at run time.

## Scope

| Part | What it does |
|---|---|
| Audio path spike, first | Browser microphone to the agent over a WebSocket and back, as an echo with no speech models, proving the path and the browser's echo cancellation before anything is built on them |
| Voice agent | A Pipecat pipeline in one Python process ([decision 016](../../decisions/016-pipecat-over-websocket.md)): speech to text, the text to `respond`, the reply spoken. It also serves the page. Only `respond` changes the session |
| Local speech | faster-whisper (English model) and Piper (one English voice) inside the agent's process, each behind this repo's own interface ([decision 017](../../decisions/017-voice-parts-behind-own-interfaces.md)), with Silero voice-activity detection to find the end of speech ([decision 010](../../decisions/010-local-speech-in-process.md)) |
| Page | A local page that streams the microphone to the agent, plays the replies, and shows what was heard and the reply text; plain HTML and JavaScript, no build step |
| Start, stop, status | One command each for the agent |
| Turn log | Every line gains `source`; voice lines add speech-to-text and reply-start timings |

## Out of scope

| Left out | Taken up in |
|---|---|
| A timer, and a page showing the current step | Step 003 |
| Recipes from Mealie, several timers, a synced screen | M2, version 1 |
| A language model for words the rules can't match | Not before M2, and only if matching falls short |
| Hosting, a public address, accounts, more than one cook at a time | Not planned for M1 |
| Text mode changes beyond the turn log's `source` field | Not planned |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | The agent running an echo pipeline, no speech models | The page, opened in a browser on the same machine, connects | The cook hears their own voice back; the round-trip time is recorded in the plan. Manual check, measured |
| 2 | A transcript | The agent's turn handler receives it | It calls `respond` exactly once and returns the reply text to speak; tested with stand-in speech-to-text and text-to-speech, no audio |
| 3 | A session at step 1 | The cook says "next" | They hear step 2 and the session is at step 2; "back", "repeat" and "how much butter?" behave as in text mode. Manual check, plus 2 |
| 4 | Speech of each accepted command form, made by Piper when the tests run, no recordings in the repo ([decision 012](../../decisions/012-test-speech-made-by-piper.md)) | It is fed to the speech-to-text the agent uses | Each transcript is matched by `respond` to the right action; runs in `make verify` with no microphone and no network |
| 5 | A turn | It ends | Its log line holds step 001's fields plus `source` (`"text"` or `"voice"`); a voice line also holds `stt_us` (speech-to-text time) and `reply_start_us` (end of speech to first reply audio), in microseconds |
| 6 | A reply playing | The cook says a command | The reply stops and the command is answered; speech that holds no command doesn't stop it. Tested with speech made by Piper, plus a manual check |
| 7 | The start command | It finishes | The agent serves the page and the WebSocket on the port from its setting; status reports it; stop ends it. With the port already in use, start fails naming the port |
| 8 | A started session, after setup | 20 voice turns run | No connection leaves the machine |
| 9 | 20 voice turns | Their log lines are summarized | The median and 95th percentile of `reply_start_us` are recorded in the plan. Measured, not a gate: the models run on the CPU |
| 10 | The agent running | A WebSocket connection arrives | It listens on the loopback address only, and accepts a connection only from its own page's origin: a connection from any other origin, such as another website open in the same browser, is refused |
| 11 | Setup on a clean clone | `make setup` runs | It installs the agent's packages from `uv.lock` and the models, each model pinned in `mise.toml` with its checksum in `mise.lock` ([decision 013](../../decisions/013-models-pinned-as-mise-tools.md)), and a second run downloads nothing. CI keeps the models between runs instead of downloading them each time |
| 12 | A reply playing through the speakers, the cook silent | The microphone picks up the reply | Voice detection doesn't take it for the cook: the reply plays to its end and no turn is logged. Manual check in the spike, before the speech models |
| 13 | Any change | The tests run | Each outside voice library is imported only by its adapter module (`pipecat` by the pipeline, `faster_whisper` by the speech-to-text adapter, `piper_tts` by the text-to-speech adapter), and every adapter passes its interface's contract tests, as does a stand-in |
| 14 | Background speech that holds no command, alone or around a command | It is heard | It gets no spoken reply and is logged as `unknown`; a command within it is answered. Tested with speech made by Piper, plus a manual check with background speech playing |
| 15 | A speech model that isn't installed | The cook starts the agent, or a model goes missing once it runs | Start fails, saying to run `make setup`, and no agent is left running; once running, the page shows the same message and the connection closes. Tested with an empty model folder and with a loader that fails |

## Constraints

| Constraint | Limit |
|---|---|
| Platform | The browser and the agent on one machine. Tested on Ubuntu 26.04, x86-64, 8 cores, 15 GB memory, no GPU, Python 3.14.10, in a virtual machine behind NAT with the browser on its host system (measured 2026-12-13) |
| Microphone access | Browsers grant it only on `localhost` or HTTPS. On the tested platform, the virtual machine's NAT forwards only TCP on `localhost`, and the WebSocket is TCP; the spike confirms the path there. Plain Linux has no such layer |
| Port | One, for the page and the WebSocket: a setting, `VOICE_PORT`, default 7890, never hard-coded |
| Downloads | Once, at setup, each pinned with a checksum. Sizes below |
| Session core | `cooking/` keeps no input or output ([decision 006](../../decisions/006-session-core-without-io.md)) and the standard library only; voice packages are used only by the agent |
| Tests | Every criterion not marked manual is a test in `make verify`, with no microphone and no network |
| Cost | None in money. GitHub Actions minutes for a longer CI run, measured in the plan |

Download sizes, x86-64 Linux, Python 3.14 wheels (PyPI, GitHub and Hugging Face APIs, read
2026-12-13):

| Item | Version | Size |
|---|---|---|
| `pipecat-ai[silero,whisper,piper]` and its dependencies, the Silero model included | 1.18.0 | about 182 MB, 73 packages less those already installed |
| Whisper `base.en` (`tiny.en`, `small.en` if measured need) | | 147.8 MB (78.1, 486.1) |
| Piper voice `en_US-lessac-medium` | | 63.2 MB |
| In all | | about 393 MB |

## Decisions

| Decision | Record |
|---|---|
| LiveKit, self-hosted and run natively: superseded by 016 | [009](../../decisions/009-livekit-native.md) |
| Local speech inside the agent's process: faster-whisper and Piper | [010](../../decisions/010-local-speech-in-process.md) |
| A fresh LiveKit key pair per start: superseded by 016 | [011](../../decisions/011-livekit-keys-per-start.md) |
| Test speech made by Piper at test time, no recordings in the repo | [012](../../decisions/012-test-speech-made-by-piper.md) |
| Speech models pinned as mise tools, installed by setup | [013](../../decisions/013-models-pinned-as-mise-tools.md) |
| Voice control commands in Python | [014](../../decisions/014-voice-control-in-python.md) |
| Tests that load a speech model run in the full check only | [015](../../decisions/015-model-tests-in-full-check.md) |
| Pipecat in one process, audio over a WebSocket | [016](../../decisions/016-pipecat-over-websocket.md) |
| Voice parts behind this repo's own interfaces | [017](../../decisions/017-voice-parts-behind-own-interfaces.md) |
| The agent's web server: FastAPI and uvicorn, at Mealie's versions | [018](../../decisions/018-web-server-fastapi-uvicorn.md) |
| By voice, only a command gets a reply or interrupts one | [019](../../decisions/019-voice-answers-commands-only.md) |
| CI caches the pinned tools and models, saved from main only; zizmor audits the workflows | [020](../../decisions/020-ci-cache-and-workflow-audit.md) |
| The voice agent turns off onnxruntime's telemetry before anything imports it | [021](../../decisions/021-onnxruntime-telemetry-off.md) |
