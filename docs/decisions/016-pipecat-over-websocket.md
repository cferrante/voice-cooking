# 016. Pipecat in one process, audio over a WebSocket

Date: 2026-12-13

## Status

Accepted

## Decision

The voice agent is a Pipecat pipeline in one Python process: the page sends the cook's
microphone audio and plays the replies over a WebSocket on one port, and Pipecat's Silero
voice-activity detection, faster-whisper and Piper services ([decision 010](010-local-speech-in-process.md))
turn speech into the session's commands and replies into speech. This supersedes the LiveKit
server and agent ([decision 009](009-livekit-native.md)) and the key pair it needed
([decision 011](011-livekit-keys-per-start.md)).

## Why

| Driver | What it means for this decision |
|---|---|
| Fewer moving parts | One process and one page, against a server, an agent, a token endpoint and a key pair: nothing to start in order, no secret to hold |
| One TCP port | The page reaches the agent on one port, a setting. A browser on a host reaches a Linux virtual machine behind NAT on `localhost` over TCP; WebRTC needs UDP and more ports |
| What the voice loop needs, provided | Pipecat handles end of speech, turn-taking and interrupting a reply, the parts the session core shouldn't build ([decision 006](006-session-core-without-io.md)) |
| Open licences throughout | Pipecat is BSD-2-Clause; a trial lock of its 73 packages holds no proprietary licence. LiveKit Agents 1.6.1 and later require `livekit-local-inference`, whose model licence allows its use only with LiveKit Agents (LiveKit Model License, updated 2024-11-25) |
| No unfixed advisory | Pipecat's four published advisories affect 1.5.0 and earlier. The last LiveKit Agents release without the proprietary model, 1.6.0, is affected by GHSA-q77r-q2p5-68vf (fixed in 1.6.10) |
| A plain page | The page streams 16-bit PCM with the browser's audio APIs and a small serializer on the Python side, so it needs no JavaScript build step; Pipecat's own browser clients (BSD-2-Clause) would need one |

Sources, read 2026-12-13: PyPI (`pipecat-ai` 1.18.0, released 2026-12-05, Python 3.11 and
later; `livekit-agents` release metadata), GitHub (`pipecat-ai/pipecat` v1.18.0 source and
advisories; `livekit/agents` advisories), Hugging Face (`livekit/turn-detector` licence).

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Download | About 182 MB of new wheels (`pipecat-ai[silero,whisper,piper]`, 213.7 MB with the development tools already installed); the Silero model ships inside the package. Against about 282 MB for LiveKit Agents |
| Licences | Piper stays GPL-3.0-or-later ([decision 010](010-local-speech-in-process.md)); `num2words` is LGPL, used as a library |
| Echo | The page plays replies through the browser's audio APIs. Whether the browser's echo cancellation then keeps the reply out of the microphone is not yet known; if it doesn't, the assistant hears itself and cuts its own replies. The step's spike tests this first |
| Rework | The LiveKit server and browser library pinned in step 002 come out; the spec's ports, keys and spike criteria change |
| Ownership | A small serializer and the page's audio code are this repo's to maintain |

## Options rejected

| Option | Why it lost |
|---|---|
| LiveKit Agents 1.9.2, accepting the model licence | A proprietary model installed with every setup, unused here; a question for a GPL-licensed agent and for an AGPL project |
| LiveKit Agents 1.6.0 | No upgrade path without the proprietary model, and a published advisory that dependency scanners flag |
| Pipecat over peer-to-peer WebRTC | Reliable echo cancellation, but UDP on ports chosen at run time, which can't be a setting, and 62 MB of video libraries |
| Our own WebSocket audio, no framework | End of speech, turn-taking and interruptions to build and test ourselves |
| The browser's speech services | Rejected in [decision 009](009-livekit-native.md) and [decision 010](010-local-speech-in-process.md) for the same reasons |

## Revisit when

- The spike shows the browser's echo cancellation doesn't hold over the WebSocket: then
  Pipecat's WebRTC transport, in the same pipeline.
- The voice parts have to serve cooks on other machines.
- Pipecat adds a dependency with a restrictive licence.
