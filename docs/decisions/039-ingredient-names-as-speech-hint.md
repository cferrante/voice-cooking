# 039. The recipe's ingredients are a hint to the speech model

Date: 2026-12-28

## Status

Accepted

## Context

The speech model often writes "butter" as "better" or "button", so the cook's question can't be matched. In the runs of
2026-12-28, eight of 20 quantity questions failed this way.

## Decision

The recipe's ingredients go to Whisper with each piece of speech, as the `hotwords` that faster-whisper accepts.

## Why

| Driver | What it means for this decision |
|---|---|
| Any ingredient, not only butter | The hint comes from the recipe being cooked, so no list of misheard words is kept by hand |
| No guess after hearing | The text is still matched exactly ([decision 005](005-commands-matched-by-rules.md)) |
| Nothing new to install | faster-whisper, already in use ([decision 010](010-local-speech-in-process.md)), has the setting |

Measured 2026-12-28: one person's 20 recorded questions, Whisper `base.en`, noise added by computer, and a hint of 14 names.

| Noise | Right without the hint | Right with it | "Butter" without | "Butter" with |
|---|---|---|---|---|
| None added | 19 of 20 | 20 of 20 | 6 of 7 | 7 of 7 |
| Low (10 dB) | 17 of 20 | 19 of 20 | 6 of 7 | 7 of 7 |
| Medium (5 dB) | 14 of 20 | 18 of 20 | 5 of 7 | 7 of 7 |
| Loud (0 dB, as loud as the voice) | 6 of 20 | 18 of 20 | 1 of 7 | 7 of 7 |

## Cost

| Item | Cost |
|---|---|
| Money and downloads | None |
| Time | The [median](../glossary.md#median-and-95th-percentile) went from 0.38 s to 0.43 s |
| A wrong ingredient | At the loudest noise, "garlic" became "butter" once. The reply names the line, so the cook can hear that it is the wrong one |
| Length | faster-whisper keeps at most 223 tokens, the pieces of words it works in, and drops the rest. Whole lines took 98 for 14 ingredients and 80 for 11; eleven names alone took 29. So a long list needs names, not whole lines |
| Not known yet | What it does to background speech, with a long list, or in a microphone in a kitchen. The step's checks measure the first two before this is accepted for a release |

## Options rejected

| Option | Why it lost |
|---|---|
| A table of misheard words ("better" means "butter") | It needs an entry for each ingredient, and changes words that were heard right |
| The closest ingredient by sound or spelling | A guess, and it would answer "How much better?" said to someone else |
| A larger speech model alone | `small.en` is a 486.1 MB download against 147.8 MB ([decision 010](010-local-speech-in-process.md)). It hasn't been compared yet; the step measures it with the hint |

## Revisit when

- The hint adds replies to background speech, or a long list makes hearing worse.
- Another speech model is chosen, in milestone M3.
