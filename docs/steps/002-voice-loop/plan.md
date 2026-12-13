# Step 002: voice loop, plan

Milestone: M1 · Step: 002 · Status: In progress

Spec: [spec.md](spec.md). Each Work row is one logical change, cited by its ID in commits,
deviations and review findings; every acceptance criterion has a row and a test. A status of
✅ counts as Done.

## Approach

| Part | How |
|---|---|
| Layout | A new package `voice/` beside `cooking/`: `control.py` (start, stop, status, keys, settings), `page.py` and `page/` (token endpoint and the page), `echo.py` (the spike), `handler.py` (transcript to reply), `stt.py` and `tts.py` (speech adapters), `agent.py` (the LiveKit worker). Run as `python -B -m voice start`, `stop`, `status` ([decision 014](../../decisions/014-voice-control-in-python.md)) |
| Core unchanged | `cooking/` stays standard library only and free of input and output; the one change there is the turn log's `source` field. A test fails if `cooking/` imports anything outside the standard library |
| Dependencies | The agent's packages are the project's run-time dependencies in `pyproject.toml` and `uv.lock`; the server and the models are tools in `mise.toml` and `mise.lock` ([decision 013](../../decisions/013-models-pinned-as-mise-tools.md)); `make setup` installs all of them |
| Settings | Ports from environment variables with free defaults: `VOICE_SIGNAL_PORT` 7880, `VOICE_RTC_TCP_PORT` 7881, `VOICE_RTC_UDP_PORT` 7882, `VOICE_PAGE_PORT` 7890. The server's config file is written at start from these, with no keys in it |
| Keys | `start` makes a random pair and hands it to the server, the agent and the page's token endpoint through their environment only ([decision 011](../../decisions/011-livekit-keys-per-start.md)) |
| Turn handler | `handle(session, transcript)` calls `respond` once and returns the reply text; the agent wraps it with the speech adapters, so the handler is tested with no audio |
| Two speeds of test | Fast tests (no models) run in `make verify-fast` on every commit. Tests that load a model (criterion 4, the adapters) run in `make verify` through `repo.mk`, before each pull request and in CI ([decision 015](../../decisions/015-model-tests-in-full-check.md)) |
| Test-first | Each row's tests are written first and seen failing for the right reason, then the code; then one break per row proves a test catches it |

## Known pitfalls, handled up front

| Pitfall | Handled in |
|---|---|
| A model downloaded on first use, unpinned, at run time | 002.1: models only from `mise.lock`; the adapters load from the installed path and never fetch |
| A wrong or damaged download accepted | 002.1: break test, a changed checksum in the lock is refused |
| A secret passed as a process argument is visible to every user in the process list | 002.3: the test reads `/proc/<pid>/cmdline` of each started process and finds no key |
| Start leaves a half-running set when one port is taken | 002.3: ports checked before anything starts; the test takes one port and expects a message naming it and nothing left running |
| Model tests slowing every commit | Two speeds of test (Approach); their times are measured in 002.7 and 002.8 |
| A synthetic voice passing where a real one fails | Decision 012's cost: the manual check in 002.9 uses a real voice, and a miss becomes a test case |
| Text-mode log lines changing shape | 002.6: step 001's field tests stay; only `source` is added |
| A cache step in CI that a pull request could poison | 002.10: zizmor's cache audit runs on the workflow that adds the cache |
| CI downloading 211 MB on every run | 002.10: the models cached between runs, timed with and without the cache. Until then each CI run downloads them |
| mise's `http` backend installs one file per tool, but faster-whisper loads a model from one folder | 002.1 pins the four Whisper files as four tools; 002.8's adapter links them into one folder |
| Another `livekit-server` on the PATH answering for the pinned one | 002.1: the test runs the binary by its path in mise's install |

## Work

| ID | Work | Test that must fail first | Done when | Status |
|---|---|---|---|---|
| 002.1 | Server and models as mise tools: LiveKit server 1.14.0; Whisper `base.en` and the Piper voice files at fixed revisions; checksums in `mise.lock` ([009](../../decisions/009-livekit-native.md), [013](../../decisions/013-models-pinned-as-mise-tools.md)) | Shell test: after `make setup` the server runs `--version` and each model file is in place; a second run downloads nothing (AC 11). Break: a changed checksum is refused | Sizes and free disk shown before the download; the test green | ✅ 2026-12-13 |
| 002.2 | The agent's Python packages as run-time dependencies, locked with `uv lock` | `cooking/` imports only the standard library (constraint). Break: a third-party import in `cooking/` fails it | Packages install from `uv.lock`; every native one has a Python 3.14 wheel; `.venv` size recorded | Not started |
| 002.3 | `python -m voice start`, `stop`, `status` ([014](../../decisions/014-voice-control-in-python.md)); a key pair per start in the environment only; ports from settings; the token endpoint and page, with `livekit-client` pinned as a mise tool ([013](../../decisions/013-models-pinned-as-mise-tools.md)) | AC 7: a taken port fails start naming it, status reports each part, stop ends all three. AC 10: no key in any process argument list, output, log or file; a token admits one room and expires within 15 minutes. Breaks: key passed as a server argument; a one-hour token | Start brings up the server and page on the set ports; stop ends them | Not started |
| 002.4 | Spike: an echo participant sends the cook's audio back | Manual check (AC 1) | The cook hears their voice from a browser on the same machine; transport and round-trip time in Evidence | Not started |
| 002.5 | The turn handler: transcript in, `respond` once, reply text out | AC 2 with stand-in speech: one `respond` call per transcript, its reply returned. Break: calling `respond` twice | AC 2 passes with no audio | Not started |
| 002.6 | Turn log: `source` on every line; `stt_us` and `reply_start_us` on voice lines | AC 5. Break: a voice line without `stt_us` | AC 5 passes; step 001's log tests still pass | Not started |
| 002.7 | Text-to-speech adapter (Piper) | Audio for a reply is non-empty, at the voice's sample rate, about as long as the text predicts. Break: an empty buffer returned | Adapter tested with no speaker; time per reply recorded | Not started |
| 002.8 | Speech-to-text adapter (faster-whisper); criterion 4 with speech made by 002.7 ([012](../../decisions/012-test-speech-made-by-piper.md)) | AC 4: each accepted command form, spoken by Piper, reaches the right action. Break: a form left out of the rules fails | AC 4 passes in `make verify`, no microphone, no network; run time recorded | Not started |
| 002.9 | The voice agent: adapters, handler, voice-activity detection, interruptions, voice log timings | The agent starts with stand-in adapters against the real server and answers one turn | Manual checks pass: commands by voice (AC 3), a reply stops when the cook speaks (AC 6) | Not started |
| 002.10 | CI: the models cached between runs; zizmor, a security linter for workflow files, pinned in `mise.toml` and run by `make verify` through `repo.mk`, beside the existing workflow lint (decision 016, written when the row starts) | `make verify` passes in CI with the speech tests. zizmor fails on a workflow with a known flaw (an unpinned action, credentials left in the checkout) and passes on the repo's own | A CI run timed with and without the cache, and zizmor's run time, in Evidence | Not started |
| 002.11 | Measurements: no connection leaves the machine; latency over 20 voice turns | AC 8: the connections of the server and agent, listed during a session, are all local. Break: a stand-in that opens an outside connection | AC 9: median and 95th percentile of `reply_start_us` in Evidence | Not started |
| 002.12 | README (set up, start, use, stop voice; Status), `AGENTS.md` commands, the architecture diagram | None: documents | README Status matches the roadmap; the diagram shows the page, server and agent | Not started |
| 002.13 | Review in a fresh context | Each finding gets an outcome below | All findings have outcomes | Not started |
| 002.14 | Close the step and merge through a pull request | `make verify` green on the branch tip and in CI | Merged | Not started |

## Evidence

What each row's checks showed: the failing run, the break, the passing run, and any
measurement.

| ID | Evidence |
|---|---|
| 002.1 | Sizes read first (2026-12-13): 233 MB to download, well within free disk. `scripts/voice-tools_test.sh` failed first: 16 cases (nothing pinned or installed); the 3 cases that test mise itself passed. One case first passed on a `livekit-server` already on the PATH, so it now runs the pinned binary by path, and fails until it is installed. `mise lock` recorded 8 tools; each large file's SHA-256 matches its source's own (Hugging Face for both models, jsDelivr for `livekit-client`, GitHub's digest for the server). `make setup`: 8 tools in 4 s; installed 60 MB server, 139 MB Whisper, 61 MB voice, 648 KB library. All 20 cases pass, in 0.4 s; `make verify-fast` 5.8 s. Breaks: a checksum removed from the lock (the pin case fails, and so does the offline second setup); the voice's URL on `main` (the fixed-revision case fails); the refusal case given the right checksum (it fails: "it installed"). Each break restored, 20 pass |

## Deviations

| # | Date | Item | Deviation | Reason |
|---|---|---|---|---|

## Review findings

| # | Finding | Outcome |
|---|---|---|
