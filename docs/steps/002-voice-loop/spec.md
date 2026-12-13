# Step 002: voice loop

## Status

Approved

## Outcome

A home cook speaks to the cooking session from a browser page and hears its replies. "next",
"back", "repeat" and "how much X?" work by voice through the same session core as text mode,
every voice turn is logged with its timings, and everything runs on one machine with no
account and no network at run time.

## Scope

| Part | What it does |
|---|---|
| Audio path spike, first | Browser microphone to a local LiveKit server and back, as an echo with no speech models, proving the path on this platform before anything is built on it |
| LiveKit server | Run natively from its pinned release binary, its ports set in a config file ([decision 009](../../decisions/009-livekit-native.md)) |
| Voice agent | A LiveKit Agents worker in Python: speech to text, the text to `respond`, the reply spoken. Only `respond` changes the session |
| Local speech | faster-whisper (English model) and Piper (one English voice) as adapters inside the agent's process, with voice-activity detection to find the end of speech ([decision 010](../../decisions/010-local-speech-in-process.md)) |
| Keys | A fresh LiveKit key pair on each start, passed only through the environment; the page gets a short-lived token for one room ([decision 011](../../decisions/011-livekit-keys-per-start.md)) |
| Room | LiveKit's name for one live voice session: the cook's page and the voice agent are its two participants, and one cooking session is one room |
| Page | A local page that joins the room with the microphone, plays the replies, and shows what was heard and the reply text |
| Start, stop, status | One command each for the server, agent and page together |
| Turn log | Every line gains `source`; voice lines add speech-to-text and reply-start timings |

## Out of scope

| Left out | Taken up in |
|---|---|
| A timer, and a page showing the current step | Step 003 |
| Recipes from Mealie, several timers, a synced screen | M2, version 1 |
| A language model for words the rules can't match | Not before M2, and only if matching falls short |
| A hosted LiveKit project, a public address, accounts | Not planned for M1 |
| Text mode changes beyond the turn log's `source` field | Not planned |

## Acceptance criteria

| # | Given | When | Then |
|---|---|---|---|
| 1 | The server and an echo participant running | The page, opened in a browser on the same machine, joins a room | The cook hears their own voice back; the transport (UDP or TCP) and round-trip time are recorded in the plan. Manual check, measured |
| 2 | A transcript | The agent's turn handler receives it | It calls `respond` exactly once and returns the reply text to speak; tested with stand-in speech-to-text and text-to-speech, no audio |
| 3 | A session at step 1 | The cook says "next" | They hear step 2 and the session is at step 2; "back", "repeat" and "how much butter?" behave as in text mode. Manual check, plus 2 |
| 4 | Speech of each accepted command form, made by Piper when the tests run, no recordings in the repo ([decision 012](../../decisions/012-test-speech-made-by-piper.md)) | It is fed to the speech-to-text the agent uses | Each transcript is matched by `respond` to the right action; runs in `make verify` with no microphone and no network |
| 5 | A turn | It ends | Its log line holds step 001's fields plus `source` (`"text"` or `"voice"`); a voice line also holds `stt_us` (speech-to-text time) and `reply_start_us` (end of speech to first reply audio), in microseconds |
| 6 | A reply playing | The cook starts speaking | The reply stops. Manual check |
| 7 | The start command | It finishes | The server, agent and page run on the ports from their settings; status reports each; stop ends all three. With a port already in use, start fails naming the port |
| 8 | A started session, after setup | 20 voice turns run | No connection leaves the machine |
| 9 | 20 voice turns | Their log lines are summarized | The median and 95th percentile of `reply_start_us` are recorded in the plan. Measured, not a gate: the models run on the CPU |
| 10 | Any run | The key pair is used | The key and secret never appear on a command line, in output, in a log or on disk; a page's token admits one room and expires within 15 minutes |
| 11 | Setup on a clean clone | `make setup` runs | It installs the server, the agent's packages and the models, each pinned in `mise.toml` with its checksum in `mise.lock` ([decision 013](../../decisions/013-models-pinned-as-mise-tools.md)), and a second run downloads nothing. CI keeps the models between runs instead of downloading them each time |

## Constraints

| Constraint | Limit |
|---|---|
| Platform | The browser, server and agent on one machine. Tested on Ubuntu 26.04, x86-64, 8 cores, 15 GB memory, no GPU, Python 3.14.10, in a virtual machine behind NAT with the browser on its host system (measured 2026-12-13) |
| Microphone access | Browsers grant it only on `localhost` or HTTPS. On the tested platform, the virtual machine's NAT forwards only TCP on `localhost`, so the spike settles how audio reaches the server there; plain Linux has no such layer |
| Ports | Settings, never 8080. Free on 2026-12-13 (`ss -ltn`): 7880 signalling, 7881 RTC over TCP, 7882 RTC over UDP, 7890 page and token endpoint |
| Downloads | Once, at setup, each pinned with a checksum. Sizes below |
| Session core | `cooking/` keeps no input or output ([decision 006](../../decisions/006-session-core-without-io.md)) and the standard library only; voice packages are used only by the agent |
| Tests | Every criterion not marked manual is a test in `make verify`, with no microphone and no network |
| Cost | None in money. GitHub Actions minutes for a longer CI run, measured in the plan |

Download sizes, x86-64 Linux, Python 3.14 wheels (PyPI, GitHub and Hugging Face APIs, read
2026-12-13):

| Item | Version | Size |
|---|---|---|
| LiveKit server | 1.14.0 | 21.0 MB |
| `livekit-agents`, `livekit`, `livekit-plugins-silero` | 1.9.2, 1.3.0, 1.9.2 | 18.4 MB |
| `faster-whisper` with `ctranslate2` | 1.2.1, 4.9.3 | 29.4 MB |
| `onnxruntime` | 1.32.0 | 27.8 MB |
| `piper-tts` | 1.9.1 | 34.8 MB |
| Whisper `base.en` (`tiny.en`, `small.en` if measured need) | | 147.8 MB (78.1, 486.1) |
| Piper voice `en_US-lessac-medium` | | 63.2 MB |
| In all, before other dependencies | | about 342 MB |

## Decisions

| Decision | Record |
|---|---|
| LiveKit, self-hosted and run natively | [009](../../decisions/009-livekit-native.md) |
| Local speech inside the agent's process: faster-whisper and Piper | [010](../../decisions/010-local-speech-in-process.md) |
| A fresh LiveKit key pair per start, held only in the environment | [011](../../decisions/011-livekit-keys-per-start.md) |
| Test speech made by Piper at test time, no recordings in the repo | [012](../../decisions/012-test-speech-made-by-piper.md) |
| Speech models pinned as mise tools, installed by setup | [013](../../decisions/013-models-pinned-as-mise-tools.md) |
| Voice control commands in Python | [014](../../decisions/014-voice-control-in-python.md) |
| Tests that load a speech model run in the full check only | [015](../../decisions/015-model-tests-in-full-check.md) |
