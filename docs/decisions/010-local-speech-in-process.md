# 010. Local speech inside the agent: faster-whisper and Piper

Date: 2026-12-13

## Status

Accepted

## Decision

Speech-to-text (faster-whisper, starting with the `base.en` model) and text-to-speech (Piper,
voice `en_US-lessac-medium`) run as adapters inside the agent's process, behind LiveKit
Agents' speech interfaces, with Silero voice-activity detection finding the end of speech
because Whisper doesn't stream.

Updated 2026-12-13: the agent is a Pipecat pipeline ([decision 016](016-pipecat-over-websocket.md)), not
LiveKit Agents, and the two engines sit behind this repo's own `Transcriber` and `Synthesizer`
interfaces ([decision 017](017-voice-parts-behind-own-interfaces.md)); Silero comes inside Pipecat's package.

## Why

| Driver | What it means for this decision |
|---|---|
| No account, no network at run time | Both models run on the CPU from files fetched once at setup |
| No more services | LiveKit publishes no Whisper or Piper plugin. Running each model as its own speech server means two more processes and ports; calling the libraries in the agent gives the same result |
| Model size chosen by measurement | `base.en` first; `small.en` if transcripts miss commands, `tiny.en` if latency is the problem. The step's latency and accuracy checks decide |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Licences (PyPI and the voice's model card, read 2026-12-13) | `faster-whisper`, `ctranslate2` and `onnxruntime`: MIT. `piper-tts` 1.9.1: GPL-3.0-or-later, so the agent as distributed is under GPL-3.0 terms; Mealie's AGPL-3.0 ([decision 002](002-mealie-conventions-when-needed.md)) can combine with it. The voice is trained on the Blizzard 2013 Lessac dataset, under that dataset's own licence |
| Download (PyPI and Hugging Face APIs, read 2026-12-13) | `faster-whisper` 1.2.1 with `ctranslate2` 4.9.3: 29.4 MB; `piper-tts` 1.9.1: 34.8 MB; `onnxruntime` 1.32.0: 27.8 MB. Whisper `base.en` 147.8 MB (`tiny.en` 78.1 MB, `small.en` 486.1 MB); voice 63.2 MB |
| Work | Two small adapters, tested against LiveKit's interfaces |
| CPU | Every turn; measured in the step that adds it |

## Options rejected

| Option | Why it lost |
|---|---|
| Each model as an OpenAI-compatible speech server | Two more services and ports to start, stop and check |
| Hosted speech services | Need accounts and the network, and cost per minute |
| The browser's own speech output (`speechSynthesis`) | No download and no GPL, but the agent no longer makes the audio: interrupting a reply and timing its first audio would be rebuilt in the page, and the voice differs by browser and operating system, some voices going through the vendor's cloud |

## Revisit when

- Measured latency or accuracy on the CPU is unusable with every model size.
- LiveKit publishes maintained local speech plugins.
- The licence terms of `piper-tts` or the voice rule out how the assistant is distributed.
