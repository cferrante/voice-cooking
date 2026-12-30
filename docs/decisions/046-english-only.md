# 046. The assistant works in English only

Date: 2026-12-30

## Status

Accepted

## Context

Mealie can hold recipes in any language. The assistant has to hear the cook, find times and amounts in the recipe, and speak
its replies, and each of those parts is made for one language.

## Decision

The assistant supports English only: English commands and questions, English recipes and an English voice.

| Point | What it means |
|---|---|
| A recipe in another language | It isn't refused. It loads and is read out, but in an English voice, and its times and amounts aren't understood |
| Checks and measurements | They use English recipes only |

## Why

| Driver | What it means for this decision |
|---|---|
| Every part would change together | The table below. Supporting half of them gives a cook a recipe they can hear but not ask about |
| Fixed rules match words ([decision 005](005-commands-matched-by-rules.md)) | Each language needs its own phrases, and each phrase is tried in speech before it is accepted, as in [decision 024](024-timer-started-by-command.md) |
| The targets aren't met yet | The [targets](../results.md#targets) are to be met in one language first |

| Part | What is English in it |
|---|---|
| Hearing | Whisper `base.en`, a model for English only ([decision 010](010-local-speech-in-process.md)) |
| Speaking | One Piper voice, `en_US-lessac-medium` (the same decision) |
| Commands, questions and replies | The phrases themselves |
| Times in a step | "second", "minute" and "hour" ([decision 023](023-timer-length-from-step-text.md)) |
| Amounts | The words for fractions and units ([decision 040](040-amounts-spoken-in-words.md)) |
| Ingredients | Plurals, and the words that never name an ingredient ([decision 037](037-ingredients-found-in-their-lines.md)) |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Who can use it | Only cooks who speak English and whose recipes are in English |
| Mealie's cooks | Some keep recipes in other languages. One of the 12 recipes in Mealie's own test data is in German |
| No warning | The assistant doesn't say that a recipe is in another language |

## Options rejected

| Option | Why it lost |
|---|---|
| A speech model for many languages, and nothing else changed | The cook would be heard, but no phrase, time or amount would match |
| A second language now | Every row of the second table, again, with a person who speaks it to check the result |
| Refuse a recipe in another language | The program would have to detect the language, and a wrong guess would turn away a recipe that works |

## Revisit when

- A cook asks for another language, and someone who speaks it can check the result.
- Mealie's maintainers ask for it as part of an integration.
