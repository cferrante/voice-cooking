# 029. The agent measures the microphone's level, with voice detection's own measure

Date: 2026-12-26

## Status

Accepted

## Context

A cook whose microphone is silent or too quiet gets no answer, and nothing on the page says why. The
page needs a [level](../glossary.md#level) to show, and it must agree with voice detection, which drops speech below a volume
limit before any of it is transcribed.

## Decision

The agent measures the level of the audio it receives, on the scale and against the limit voice
detection uses, decides when the microphone isn't heard, and sends both to the page, which only shows
them.

Updated 2026-12-31: changed in part by [047](047-speech-counts-after-two-readings.md): speech is heard after 0.064 s
at the limit, not the 0.2 s given below.

## Why

| Driver | What it means for this decision |
|---|---|
| The bar and voice detection must not disagree | One measure and one limit serve both. A bar that stays past its mark for 0.2 s of speech means the speech is [heard](../glossary.md#heard), because detection compares the same number |
| The whole path is checked | The bar moves only when sound has crossed the browser and the connection and reached the agent |
| "Too quiet" needs to know that it is speech | Voice detection, in the agent, already scores that. The page would see only loudness, and call a running tap a quiet cook |
| The rules are tested without a browser | When a message shows and clears is Python, tested with generated audio and a clock the test controls. The page's own code is checked by hand |

## Cost

| Item | Cost |
|---|---|
| Money | None; no new package or model |
| Time to measure the level | [Median 37 µs, 95th percentile 57 µs](../glossary.md#median-and-95th-percentile), over 1,950 readings on 2026-12-26 (Ubuntu 26.04, x86-64, 8 cores), about 31 times a second |
| Data to the page | About 50 bytes a message, at least 5 times a second, on the [loopback address](../glossary.md#loopback-address) |
| Before the speech models are loaded | The bar doesn't move for the first few seconds of the first connection, as the agent isn't listening yet |
| Tie to the voice framework | Reading the detector's score and volume depends on how Pipecat's detector works inside, so an update may break it. Its version is locked, the code stays in the one module that imports it ([decision 017](017-voice-parts-behind-own-interfaces.md)), and a test covers it |

## Options rejected

| Option | Why it lost |
|---|---|
| The page measures the level | It could move as soon as the microphone opens. But the browser's simple loudness isn't the detector's measure, so the mark would be a guess, and the page can't tell speech from noise |
| The page measures for the bar, the agent decides on the messages | Two measures that can contradict each other: a bar that stays well past the mark beside "[too quiet](../glossary.md#too-quiet)" |
| Messages with no bar | The cook learns that the volume is too low, but not whether a change was enough |

## Revisit when

- The agent moves to another machine, where the level would cross a network.
- A Pipecat update changes how its detector measures volume, or offers the level itself.
