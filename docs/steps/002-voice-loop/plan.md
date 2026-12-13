# Step 002: voice loop, plan

Milestone: M1 · Step: 002 · Status: In progress

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done.

## Approach

| Part | How |
|---|---|
| Layout | A new package `voice/` beside `cooking/`: `interfaces.py` (`Transcriber`, `Synthesizer`), `handler.py` (transcript to reply), `stt_whisper.py` and `tts_piper.py` (adapters), `pipeline.py` (the Pipecat pipeline and its glue), `wire.py` (the page's wire format), `echo.py` (the spike), `control.py` (start, stop, status, settings) and `page/` (HTML and JavaScript). Run as `python -B -m voice start`, `stop`, `status` ([decision 014](../../decisions/014-voice-control-in-python.md)) |
| One process | The agent serves the page and the WebSocket on one port and runs the pipeline ([016](../../decisions/016-pipecat-over-websocket.md)); `web.py` serves them with FastAPI under uvicorn ([018](../../decisions/018-web-server-fastapi-uvicorn.md)) |
| Boundaries | Each outside library is imported by one module only: `pipecat` by `pipeline.py`, `faster_whisper` by `stt_whisper.py`, `piper_tts` by `tts_piper.py`; a test checks it, and contract tests hold each adapter and a stand-in to its interface ([017](../../decisions/017-voice-parts-behind-own-interfaces.md)) |
| Core unchanged | `cooking/` stays standard library only and free of input and output; the one change there is the turn log's `source` field. A test fails if `cooking/` imports anything outside the standard library |
| Dependencies | The agent's packages are run-time dependencies in `pyproject.toml` and `uv.lock`; the models are tools in `mise.toml` and `mise.lock` ([decision 013](../../decisions/013-models-pinned-as-mise-tools.md)); `make setup` installs both |
| Settings | `VOICE_PORT`, default 7890. The agent listens on the loopback address only |
| Turn handler | `handle(session, transcript)` calls `respond` once and returns the reply text; the pipeline wraps it with the speech interfaces, so the handler is tested with no audio |
| Two speeds of test | Fast tests (no models) run in `make verify-fast` on every commit. Tests that load a model (criterion 4, the adapters' contract tests) run in `make verify` through `repo.mk`, before each pull request and in CI ([decision 015](../../decisions/015-model-tests-in-full-check.md)) |
| Test-first | Each row's tests are written first and seen failing for the right reason, then the code; then one break per row proves a test catches it |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| A model downloaded on first use, unpinned, at run time | 002.1: models only from `mise.lock`; the adapters load from the installed path and never fetch |
| A wrong or damaged download accepted | 002.1: break test, a changed checksum in the lock is refused |
| Another website open in the same browser connecting to the agent's WebSocket on `localhost` | 002.3: the agent checks the connection's origin; the test connects with a foreign origin and is refused (AC 10) |
| The agent reachable from the network | 002.3: it binds the loopback address only; the test reads the listening address (AC 10) |
| Start leaving a process behind when the port is taken | 002.3: the port is checked first; the test takes it and expects a message naming it and nothing left running |
| The browser's echo cancellation not holding over a WebSocket, so the assistant hears itself | 002.4: the spike tests it (AC 12) before any model; if it fails, decision 016's fallback, Pipecat's WebRTC transport |
| Framework code spreading past its adapter | Import-boundary test from 002.2 (AC 13) |
| Model tests slowing every commit | Two speeds of test (Approach); their times are measured in 002.7 and 002.8 |
| Installing a changed lock before it is approved: any check run by `uv run --locked` brings `.venv` in line with `uv.lock` | Trial locks go in a scratch copy; a reverted lock is followed by `uv sync --locked`, which also removes packages the lock no longer names |
| A larger environment slowing the per-commit check | Measured in 002.2; a follow-up is weighed if it keeps growing |
| A synthetic voice passing where a real one fails | Decision 012's cost: the manual check in 002.9 uses a real voice, and a miss becomes a test case |
| Text-mode log lines changing shape | 002.6: step 001's field tests stay; only `source` is added |
| A cache step in CI that a pull request could poison | 002.10: zizmor's cache audit runs on the workflow that adds the cache |
| CI downloading 211 MB on every run | 002.10: the models cached between runs, timed with and without the cache. Until then each CI run downloads them |
| mise's `http` backend installs one file per tool, but faster-whisper loads a model from one folder | 002.1 pins the four Whisper files as four tools; 002.8's adapter links them into one folder |
| Another `livekit-server` on the PATH answering for the pinned one | 002.1: the test ran the binary by its path in mise's install; the pin itself goes in 002.15 |

## Work

Rows are in build order; 002.15 was added with decision 016 and runs second.

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 002.1 | Server and models as mise tools: LiveKit server 1.14.0; Whisper `base.en` and the Piper voice files at fixed revisions; checksums in `mise.lock` ([009](../../decisions/009-livekit-native.md), [013](../../decisions/013-models-pinned-as-mise-tools.md)) | Shell test: after `make setup` the server runs `--version` and each model file is in place; a second run downloads nothing (AC 11). Break: a changed checksum is refused | Sizes and free disk shown before the download; the test green | ✅ 2026-12-13 |
| 002.15 | Take out the LiveKit server and browser library pins that 002.1 added ([016](../../decisions/016-pipecat-over-websocket.md)) | `scripts/voice-tools_test.sh` lists only the six model files; the server and library cases go | No LiveKit pin in `mise.toml` or `mise.lock`; `make setup` and the test pass | ✅ 2026-12-13 |
| 002.2 | Pipecat with its Silero, Whisper and Piper extras as run-time dependencies, locked with `uv lock`; the import-boundary test (AC 13) | Each voice package is found (`find_spec`, no import); `cooking/` imports only the standard library. Breaks: a third-party import in `cooking/`; `pipecat` imported outside `pipeline.py` | Packages install from `uv.lock`; every native one has a Python 3.14 wheel; download size and `.venv` size recorded | ✅ 2026-12-13 |
| 002.3 | `python -m voice start`, `stop`, `status`; `VOICE_PORT`; loopback only; the origin check; the page served | AC 7: a taken port fails start naming it, status reports the agent, stop ends it. AC 10: the listening address is loopback; a foreign origin is refused. Breaks: binding all addresses; accepting any origin | Start serves the page on the set port; stop ends it | ✅ 2026-12-13 |
| 002.4 | Spike: an echo pipeline over the WebSocket, no models; the page's audio code and wire format | Manual checks (AC 1, AC 12) | The cook hears their voice from a browser on the same machine, round trip in Evidence; a reply played aloud isn't taken for the cook | ✅ 2026-12-13 |
| 002.5 | The turn handler: transcript in, `respond` once, reply text out | AC 2 with stand-in speech: one `respond` call per transcript, its reply returned. Break: calling `respond` twice | AC 2 passes with no audio | ✅ 2026-12-13 |
| 002.6 | Turn log: `source` on every line; `stt_us` and `reply_start_us` on voice lines | AC 5. Break: a voice line without `stt_us` | AC 5 passes; step 001's log tests still pass | ✅ 2026-12-13 |
| 002.7 | `Synthesizer` interface, its contract tests, and the Piper adapter ([017](../../decisions/017-voice-parts-behind-own-interfaces.md)) | Contract (AC 13): audio for a reply is non-empty 16-bit mono at the stated rate, about as long as the text predicts; the stand-in passes too. Break: an empty buffer returned | Adapter tested with no speaker; time per reply recorded | Not started |
| 002.8 | `Transcriber` interface, its contract tests, and the faster-whisper adapter; criterion 4 with speech made by 002.7 ([012](../../decisions/012-test-speech-made-by-piper.md)) | AC 4: each accepted command form, spoken by the `Synthesizer`, reaches the right action through the `Transcriber`. Break: a form left out of the rules fails | AC 4 passes in `make verify`, no microphone, no network; run time recorded | Not started |
| 002.9 | The pipeline: Pipecat glue for the two interfaces, the handler, voice detection, interruptions, voice log timings | The pipeline answers one turn with stand-in adapters, no models | Manual checks pass: commands by voice (AC 3), a reply stops when the cook speaks (AC 6) | Not started |
| 002.10 | CI: the models cached between runs; zizmor, a security linter for workflow files, pinned in `mise.toml` and run by `make verify` through `repo.mk`, beside the existing workflow lint (its decision record written when the row starts) | `make verify` passes in CI with the speech tests. zizmor fails on a workflow with a known flaw (an unpinned action, credentials left in the checkout) and passes on the repo's own | A CI run timed with and without the cache, and zizmor's run time, in Evidence | Not started |
| 002.11 | Measurements: no connection leaves the machine; latency over 20 voice turns | AC 8: the agent's connections, listed during a session, are all local. Break: a stand-in that opens an outside connection | AC 9: median and 95th percentile of `reply_start_us` in Evidence | Not started |
| 002.12 | README (set up, start, use, stop voice; Status), `AGENTS.md` commands, the architecture diagram | None: documents | README Status matches the roadmap; the diagram shows the page and the agent | Not started |
| 002.13 | Review in a fresh context | Each finding gets an outcome below | All findings have outcomes | Not started |
| 002.14 | Close the step and merge through a pull request | `make verify` green on the branch tip and in CI | Merged | Not started |

## Evidence

What each row's checks showed: the failing run, the break, the passing run, and any
measurement.

| ID | Evidence |
|---|---|
| 002.1 | Sizes read first (2026-12-13): 233 MB to download, well within free disk. `scripts/voice-tools_test.sh` failed first: 16 cases (nothing pinned or installed); the 3 cases that test mise itself passed. One case first passed on a `livekit-server` already on the PATH, so it now runs the pinned binary by path, and fails until it is installed. `mise lock` recorded 8 tools; each large file's SHA-256 matches its source's own (Hugging Face for both models, jsDelivr for `livekit-client`, GitHub's digest for the server). `make setup`: 8 tools in 4 s; installed 60 MB server, 139 MB Whisper, 61 MB voice, 648 KB library. All 20 cases pass, in 0.4 s; `make verify-fast` 5.8 s. Breaks: a checksum removed from the lock (the pin case fails, and so does the offline second setup); the voice's URL on `main` (the fixed-revision case fails); the refusal case given the right checksum (it fails: "it installed"). Each break restored, 20 pass |
| 002.3 | Decision 018 written first: FastAPI and uvicorn at Mealie's versions; locked and scanned before install: 5 packages, 0.4 MB, MIT, BSD-3-Clause and Apache-2.0. `tests/test_voice_control.py` failed first: `No module named 'voice'`. With `voice/control.py` (standard library only), `voice/web.py` (the only module importing FastAPI and uvicorn) and `voice/__main__.py`: 8 pass, and the boundary test covers `fastapi` and `uvicorn`. Breaks: uvicorn bound to all addresses (the loopback case fails: `listening beyond loopback: {'00000000'}`); the origin check turned off (all three refusal cases fail). Restored: 8 pass. ruff asked for Python 3.14's unparenthesized `except`; a redundant `URLError` (an `OSError`) was dropped. `make verify-fast`: 84 tests, 10.9-18.0 s over 3 runs. Manual check passed 2026-12-13: start, status, a second start refused, the page and `/health` opened in a browser on the host of a Linux virtual machine behind NAT (the agent bound to loopback inside it), stop, and status after; its steps are in the pull request |
| 002.6 | Tests first in `tests/test_turnlog.py`: 8 failed, as `Turn` had no `source`. `Turn` gains `source` (`text` by default, so text mode's code is unchanged), and `stt_us` and `reply_start_us`, which only a voice turn holds and must hold; any other mix is refused when the turn is made, so a wrong line can't be written. A typed turn's line leaves the speech timings out. Step 001's every-field test now expects `source` too, its only change; its other log tests pass unchanged. Break: a voice turn without `stt_us` accepted (its case fails). Restored: 13 pass, 114 in all. The pipeline fills the voice timings in 002.9 |
| 002.5 | `tests/test_voice_handler.py` failed first: `No module named 'voice.handler'`. With `voice/interfaces.py` (`Transcriber`, and a `Synthesizer` that yields audio in chunks so the first can play before the last is made) and `voice/handler.py`: 5 pass, through a stand-in transcriber and synthesizer, with no audio or model. A voice turn's reply equals a typed one's in text mode. A blank transcript (noise, a cough) is not a turn: `respond` isn't called and nothing is said. One test first failed on its own expectation (a reply begins "Step 2 of 6:"), so it now compares with text mode's reply instead of a written string. Breaks: `respond` called twice (2 cases fail); a blank transcript taken as a turn (2 cases fail). Restored: 5 pass |
| 002.4 | Tests first, each failing for the right reason: `tests/test_voice_wire.py` and `tests/test_voice_echo.py` (`No module named 'voice.wire'`, `'voice.echo'`), a ping over the WebSocket (timed out with no pong) and the capture script (404). `voice/wire.py` bounds each message (audio: whole 16-bit samples, at most one second; control: a JSON object with a string `type`, at most 4096 characters), and a refused message is logged while the connection stays open; uvicorn's message limit is 64 KiB. `voice/echo.py` keeps the half second before voice detection fires and caps an utterance at 15 s; `voice/pipeline.py` uses Pipecat's `PipelineWorker` and `WorkerRunner`, since `PipelineTask` and `PipelineRunner` are deprecated in 1.18 and go in 2.0; the retired-name test now reads full dotted module names and refuses `pipecat.pipeline.task` and `pipecat.pipeline.runner` (failed first: no dotted-name scanner; break: `pipeline.py` importing the old runner, caught). Breaks: no pong, no pre-roll trim, no audio size bound; each caught. 101 tests pass; `make verify-fast`: 18.8-22.1 s over 3 runs, up from 10.9-18.0 s, as each agent start in the tests now loads Pipecat (about 3 s). Manual check passed 2026-12-13, a browser on the host of a Linux virtual machine behind NAT, through speakers: echo cancellation reported on; connection round trip median 4.7 ms; the sentence played back whole, first word included (AC 1); three utterances, the last at a higher volume, each played once, with none heard during playback (AC 12) |
| 002.15 | The new case "no LiveKit pin remains" failed first, naming both pins. With the two entries out of `mise.toml` and `mise.lock` refreshed (20 lock lines fewer), `make setup` passed and all 16 cases pass. Break: the server pin put back; the case fails naming it, and the offline second setup fails too. Restored: 16 pass, `make verify-fast` passes. The copies already installed stay in mise's install folder until pruned |
| 002.2 | `tests/test_dependencies.py` failed first: `pipecat`, `faster_whisper` and `piper` not found; the core and boundary tests passed (no `voice/` yet). An earlier lock with LiveKit Agents, left in place while its licence was weighed, had been installed into `.venv` by a check run against it; `uv sync --locked` removed it before this row's run, and nothing of it was committed. `uv lock`: 73 packages, 213.7 MB of wheels (182 MB new), all with a Python 3.14 Linux wheel except `docopt` 0.6.2 (pure Python, built from source); licences scanned: nothing proprietary, Piper GPL-3.0, `num2words` LGPL. `uv sync --locked`: `.venv` 90 MB → 588 MB. All 6 tests pass. Breaks: `import numpy` in `cooking/recipe.py` (the core test fails); a `voice/stray.py` importing `pipecat` (the boundary test fails, naming it). Restored: 6 pass. `make verify-fast`: median 12.4 s over 5 runs (9.6-16.3 s), against one 5.8 s run in 002.1; `scripts/py-check_test.sh` takes 12.9 s of it. Compiling installed packages' bytecode at install time was tried and dropped: uv then recompiles on every `uv run`. A manual check showed `import piper` warns that Piper 1.9 renamed it `piper_tts` (removed in 2.0): the boundary test now names `piper_tts`, and a new case refuses the retired name (break: an adapter importing `piper`, caught; 7 pass) |

## Deviations

| # | Date | Item | Deviation | Reason |
|---|---|---|---|---|
| 1 | 2026-12-13 | 002.2 | LiveKit replaced by Pipecat over a WebSocket ([016](../../decisions/016-pipecat-over-websocket.md)), behind this repo's own interfaces ([017](../../decisions/017-voice-parts-behind-own-interfaces.md)); spec criteria 1, 7, 10 and 11 amended, 12 and 13 added; row 002.15 takes out the LiveKit pins 002.1 added; rows 002.2-002.9 rewritten | Locking `livekit-agents` 1.9.2 showed it requires `livekit-local-inference`, whose model licence allows use only with LiveKit Agents; 1.6.0, the last release without it, has advisory GHSA-q77r-q2p5-68vf. The spec's LiveKit sizes were also wrong: 1.9.2 pins `livekit` 1.2.1, not 1.3.0, and adds 94 MB |

## Review findings

| # | Finding | Outcome |
|---|---|---|
