# 017. Voice parts behind this repo's own interfaces

Date: 2026-12-13

## Status

Accepted

## Decision

Each outside voice library sits behind a small interface this repo defines, in one adapter
module that alone may import it: speech to text behind `Transcriber`, text to speech behind
`Synthesizer`, the voice framework behind the pipeline module, and the page and the agent
speak a wire format written down here; a test holds each library to its module, and contract
tests hold every adapter to its interface.

## Why

| Driver | What it means for this decision |
|---|---|
| The voice stack is the part most likely to change | The framework ([decision 016](016-pipecat-over-websocket.md)), the speech engines and the models ([decision 010](010-local-speech-in-process.md)) are chosen on today's measurements and licences; each has a revisit trigger |
| A change should be one file | With the library confined to its adapter, replacing Whisper, Piper or Pipecat rewrites that adapter and nothing else |
| Tests outlive the engines | The speech tests ([decision 012](012-test-speech-made-by-piper.md)) and the turn handler's tests run against the interfaces, so they check any replacement unchanged |
| The same pattern already holds the core | The session core has no input or output ([decision 006](006-session-core-without-io.md)) and a test keeps it to the standard library; the voice parts get the same kind of boundary |

The seams:

| Interface | Shape | First adapter |
|---|---|---|
| Session | `handle(session, transcript)` returns the reply text | The cooking core, through `respond` |
| `Transcriber` | Audio (16-bit mono PCM and its sample rate) in, text out | `voice/stt_whisper.py`, faster-whisper |
| `Synthesizer` | Text in, audio (16-bit mono PCM and its sample rate) out | `voice/tts_piper.py`, Piper |
| Pipeline | Wires voice detection, the two interfaces and the session into one running agent | `voice/pipeline.py`, Pipecat |
| Wire format | Binary frames of 16-bit mono PCM each way; JSON text messages for what was heard, the reply and "stop playing" | `voice/page/` and the pipeline's serializer |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Code | Two thin classes that let Pipecat call `Transcriber` and `Synthesizer` instead of its own Whisper and Piper services; estimated at tens of lines each, measured in step 002 |
| Tests | An import-boundary test, and one contract test set per interface run against each adapter and a stand-in |
| Features | Whatever Pipecat's own speech services add beyond the interfaces, such as streaming partial transcripts, is out of reach until an interface grows to carry it |

## Options rejected

| Option | Why it lost |
|---|---|
| Pipecat's own Whisper and Piper services, used directly | Less code today, but the framework then reaches every speech call and test, and replacing it means rewriting them |
| Interfaces without a boundary test | Nothing stops an import of the framework from spreading one convenient call at a time |

## Revisit when

- An interface blocks a feature a cook needs, such as partial transcripts for faster replies:
  then the interface grows, in its own record.
- The glue classes, measured, add delay to a turn.
