# 031. The browser's automatic volume stays on

Date: 2026-12-26

## Status

Accepted

## Context

The page asks the browser to adjust the microphone's volume automatically. In Chrome on Windows the system's
input volume then moved by itself during a session, from 50 to 97, so a cook's own setting may not last. The
other choice is to ask the browser not to.

## Decision

The page keeps asking the browser for automatic volume, and the README says that it may move the system's
input volume.

## Why

Measured on 2026-12-26 in Chrome 159 with no window, on Linux: two sentences spoken by Piper
([decision 012](012-test-speech-made-by-piper.md)) over faint room noise, the quietest first, at a volume limit of
0.6. The recording and the agent were the same both times, and only this setting changed.

| Made quieter by | [Heard](../glossary.md#heard) with automatic volume | Heard without it |
|---|---|---|
| 25 [dB](../glossary.md#decibel-db) | 2 of 2 | 2 of 2 |
| 35 dB | 2 | 0 |
| 45 dB | 2 | 0 |
| 55 dB | 0 | 0 |

| Driver | What it means for this decision |
|---|---|
| Being heard comes first | Automatic volume made speech about 20 dB quieter still heard. Not being heard is the fault this step exists to fix |
| The cook is across the kitchen, not at the microphone | Their voice is often faint, which is where the setting helps |
| The page shows the level | If the volume moves, the bar shows what the agent receives |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| The system's input volume | It can move during a session and stay changed after Stop, for other programs too. The cook has to put it back |
| Background sound | It is made louder too. In a manual check with a television on, sound other than a command was heard as speech after the volume had gone up. It got no reply |
| The reading in [decision 030](030-volume-limit-from-real-microphone.md) | It needs a rule for when the volume moves |

## Options rejected

| Option | Why it lost |
|---|---|
| Automatic volume off | Speech 35 and 45 dB quieter was no longer heard. Whether it would also keep the system's volume still wasn't tested |
| A switch on the page | Asks the cook to choose between two effects they can't see |

## Revisit when

- Turn logs show background speech answered more often than [decision 028](028-questions-answered-by-rule-and-wait.md)
  allows.
- A cook reports that the changed input volume spoiled a call or another program.
- The assistant runs on a Mac, where the browser may treat the system's volume differently.
