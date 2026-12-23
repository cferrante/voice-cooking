# 021. The voice agent turns off onnxruntime's telemetry before anything imports it

Date: 2026-12-13

## Status

Accepted

## Decision

The `voice` package sets `ORT_DISABLE_TELEMETRY=1` in its `__init__.py`, before any of its
modules can import onnxruntime. It sets the value outright, not as a default, so an
environment that holds `ORT_DISABLE_TELEMETRY=0` can't turn the telemetry back on. Every way
the agent starts (`python -m voice`, the tests, an import of `voice.web`) runs that line
first.

## Why

| Driver | What it means for this decision |
|---|---|
| The cook's kitchen stays private | Acceptance criterion 8 of step 002: no connection leaves the machine during a session |
| onnxruntime sends telemetry on import | onnxruntime 1.32.0, which Silero VAD and Piper run on, opens HTTPS to `mobile.events.data.microsoft.com` about 7 s after it is imported, with no model loaded and no audio heard (measured in step 002, row 002.11). Its library holds that endpoint and the `ORT_DISABLE_TELEMETRY` switch |
| The switch is read at import | Measured: with `ORT_DISABLE_TELEMETRY=1` set before the import, the process makes no outside connection in 15 s; with `=0`, it connects again |
| One place covers every start | pipecat, piper-tts and faster-whisper all depend on onnxruntime. The package's own `__init__.py` runs before any of them, however the agent is started |
| Adapters own their libraries | Setting an environment variable imports nothing, so decision 017 still holds: onnxruntime is imported only by the libraries the adapters wrap |

## Cost

| Item | Cost |
|---|---|
| Money and downloads | None |
| A global side effect | Importing `voice` changes its own process's environment, and so that of any child process it starts. That is the intent: nothing the agent runs should send telemetry |
| A later onnxruntime | Could rename the switch or add another endpoint. The connection test of criterion 8 watches the running agent for 15 s, so it fails on a connection like this one, which stays open; it samples every 0.25 s, so a connection opened and closed between two samples isn't seen |
| Not covered | A program that imports onnxruntime before it imports `voice`; none in this repo does |

## Options rejected

| Option | Why it lost |
|---|---|
| Remove onnxruntime | Silero VAD and Piper need it; replacing both is a new speech stack for one setting |
| Call `onnxruntime.disable_telemetry_events()` | It needs onnxruntime imported outside the adapters, against decision 017, and by the time it runs the import has already started the telemetry |
| Set the variable only in `python -m voice` | A test or a program that imports `voice.web` directly would still send |
| Set it in `mise.toml`'s environment | Covers only commands started through mise; a direct start of the agent would still send |
| Block it with a firewall rule | Lives on one machine, outside the repo: a new clone would send until someone set it up |

## Revisit when

- onnxruntime changes or removes `ORT_DISABLE_TELEMETRY`, or its telemetry is turned off by
  default.
- The agent stops depending on onnxruntime.
- The agent runs where a policy outside the repo already blocks outside connections, such as
  a container with no network.
