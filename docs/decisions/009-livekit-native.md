# 009. LiveKit, self-hosted and run natively

Date: 2026-12-13

## Status

Superseded by 016

Replaced by [decision 016](016-pipecat-over-websocket.md): Pipecat in one process.

## Decision

Real-time voice runs through a LiveKit server started from its pinned release binary on the
same machine as the agent, with a LiveKit Agents worker in Python as the voice agent.

## Why

| Driver | What it means for this decision |
|---|---|
| A voice loop needs more than speech models | WebRTC audio from the browser, end-of-speech detection and interruptions come with LiveKit; this repo doesn't rebuild them |
| The core runs in the agent's process | LiveKit Agents is Python, so the agent calls `respond` directly ([decision 003](003-python-session-core.md)) with no second service |
| One binary, no container | The server is a single Go binary. WebRTC audio needs a direct path from the browser to the server; a container adds a network layer in between, and on the tested platform, a Linux virtual machine behind NAT, a second NAT |
| A hosted path later | The same agent runs against a hosted LiveKit project by changing the server address and the keys it reads from the environment ([decision 011](011-livekit-keys-per-start.md)) |

## Cost

| Item | Cost |
|---|---|
| Money | None: Apache-2.0, self-hosted |
| Download | Server 1.14.0, 21.0 MB (`livekit_1.14.0_linux_amd64.tar.gz`, GitHub releases, read 2026-12-13). `livekit-agents` 1.9.2, `livekit` 1.3.0, `livekit-plugins-silero` 1.9.2: 18.4 MB of wheels (PyPI, read 2026-12-13) |
| Ports | Signalling 7880, RTC over TCP 7881, RTC over UDP 7882, each a setting |
| Upkeep | A server, a worker and a page to start, stop and check together |

## Options rejected

| Option | Why it lost |
|---|---|
| LiveKit in a container | An extra network layer between the browser and the server, for one binary that needs no isolation |
| The browser's own speech recognition | Commonly sends audio to the browser vendor's servers, so it isn't local, and it leaves speech output and interruptions to be built |
| A hosted LiveKit project now | Needs an account and the network; the first milestone runs on one machine |

## Revisit when

- The spike can't carry audio between the browser and the server on the tested platform.
- The system has to serve people beyond one machine.
