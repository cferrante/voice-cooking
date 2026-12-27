# 030. Voice detection's volume limit is set by a reading from a real microphone

Date: 2026-12-26

## Status

Accepted

Updated 2026-12-26: the input volume may not stay where it is set. During a session in Chrome on Windows it
went from 50 to 97, most likely moved by the browser's automatic volume
([decision 031](031-browser-automatic-volume-stays-on.md)). A rule for when the reading counts was added below,
before any reading was taken.

Updated 2026-12-27: the reading was taken, and the limit stays at 0.6. All ten commands were heard, at levels
of 0.66 to 0.86, with the input volume still at 50 afterwards. It covers one person and one microphone, the
one on a pair of wired earphones.

## Context

[Voice detection](../glossary.md#voice-detection) ignores speech below a [volume limit](../glossary.md#volume-limit), and the limit in use is the framework's default,
never checked against a cook's microphone. In two people's first sessions nothing was heard until the
microphone's input settings were changed. A lower limit may hear a quiet cook, but it also lets in more
background speech.

## Decision

The limit stays at 0.6 until the level bar exists ([decision 029](029-agent-measures-microphone-level.md)),
then a reading from a real microphone at a middling input volume decides, by the rule below, whether it
becomes 0.4.

A person sets the system's input volume to 50 of 100, says ten commands at their usual distance and
voice, and reads from the agent's log whether each one was [heard](../glossary.md#heard), and its highest level. The settings that failed in the first
sessions weren't written down. Turning the volume down until speech is missed would find a level just
under the limit every time, so the setting is fixed here, before the reading.

| Reading | Limit |
|---|---|
| At least 8 of the 10 aren't heard at 0.6 but reach 0.4 | 0.4, kept only if both checks below pass |
| At least 8 of the 10 are heard at 0.6 | 0.6: a middling setting is loud enough on this microphone |
| Anything else: fainter, mixed, or not recognised as speech | 0.6: a limit of 0.4 wouldn't reliably help, and the page's message tells the cook what to do |

The input volume is set to 50 just before Start, and noted again after the tenth command.

| Input volume after the ten commands | What happens |
|---|---|
| Still 50 | The reading counts |
| Moved, the first time | The reading doesn't count. The volume is set back to 50 and the ten commands are said once more |
| Moved again | The result is inconclusive, and the limit stays at 0.6 |

| Check at 0.4 | Pass |
|---|---|
| The same ten commands, at the same setting | At least 8 are detected and get the right reply |
| Ten minutes of background speech, simulated with a television, nobody speaking to the assistant | At most two turns get a reply or are taken for a command, the limit in [decision 028](028-questions-answered-by-rule-and-wait.md) |

If either check fails, the limit goes back to 0.6.

The ten levels, and the results of any checks, are recorded under Evidence in
[step 006's plan](../steps/006-microphone-not-heard/plan.md). A dated note here then gives the summary
and the limit chosen.

## Why

The rule counts commands heard, not commands whose level reaches 0.6: a level can touch the limit too
briefly for the command to be heard ([too quiet](../glossary.md#too-quiet)).

Measured on 2026-12-26: 13 commands spoken by Piper, over silence, made quieter in steps of [decibels](../glossary.md#decibel-db) (dB).

| Made quieter by | Detected at 0.6 | Detected at 0.4 | Read correctly by Whisper |
|---|---|---|---|
| 20 dB | 12 of 13 | 13 | 13 |
| 30 dB | 8 | 13 | 13 |
| 35 dB | 1 | 12 | 13 |
| 40 dB | 0 | 12 | 13 |
| 50 dB | 0 | 3 | 11 |

| Driver | What it means for this decision |
|---|---|
| Speech is lost that could be understood | From 30 to 40 dB quieter, the limit drops commands that Whisper reads correctly |
| One microphone isn't every microphone | The reading covers one system and one microphone. It can show that the limit is too strict, not that it suits everyone |
| Computer-generated speech isn't a cook speaking | The commands spoken by Piper ([decision 012](012-test-speech-made-by-piper.md)) have no room noise, no distance from a microphone and no browser adjusting the volume. The measurement shows that the limit loses quiet speech, but only a real voice can show whether 0.6 is too high |
| Background speech must stay almost unanswered | The gain is accepted only with the same background check that the question rules had to pass |
| The rule is written before the reading | The numbers can't be explained away afterwards to suit either answer |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| A person's time | One reading of ten commands; if the limit moves, the ten commands again and ten minutes of background speech |
| If the limit becomes 0.4 | More background speech is transcribed and logged as `unknown`, which takes processor time; how much more is what the background check shows |
| If it stays at 0.6 | A quiet cook must turn the input volume up, now told so by the page |

## Options rejected

| Option | Why it lost |
|---|---|
| Keep 0.6 and only tell the cook | Simplest, but in both first sessions nothing was heard until the settings were changed, so ordinary settings may fall below the limit |
| Lower it to 0.4 now | Rests on computer-generated speech alone, with nothing known about real levels or the extra background speech |
| No volume limit, only the detector's score for speech | Little gain over 0.4 in the measurement (13 of 13 against 12 at 40 dB), and nothing left to hold back distant talk |
| A setting the cook changes | Asks the cook to solve the problem, and most would never find it |

## Revisit when

- The assistant runs on a Mac: the same reading is taken there, since the same number on another system's
  slider, or another microphone, isn't the same loudness.
- A cook sees the too-quiet message at a normal distance and input volume.
- Turn logs show background speech answered more often than the check allowed.
- The speech or voice detection model changes.
