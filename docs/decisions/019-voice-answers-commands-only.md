# 019. By voice, only a command gets a reply or interrupts one

Date: 2026-12-13

## Status

Accepted

## Decision

In voice mode, an utterance is answered only when one of its sentences or clauses (split at a
full stop, question or exclamation mark, comma or semicolon) is a command the rules accept: the
last such one alone goes to `respond`, once. Any other utterance gets no spoken reply,
and is still logged, as `unknown`. A reply stops only for an utterance that holds a command,
once it is transcribed, not for any sound voice detection takes for speech. Text mode is
unchanged: a typed line that isn't a command still gets "I can't do that yet."

Updated 2026-12-24: changed in part by [028](028-questions-answered-by-rule-and-wait.md). A question that
fixed rules accept now gets a reply too, by voice and in text mode, and that reply waits for any that is
playing. A "how much" that the rules can't answer from the recipe no longer interrupts.

## Why

| Driver | What it means for this decision |
|---|---|
| A kitchen isn't quiet | A manual check with background speech playing gave ten voice turns in a row, every one the background's words, each answered "I can't do that yet."; voice detection fired 26 times |
| The cook's command reaches the session | The cook's "next", said over the background speech, was heard as "Good night. Next." and refused whole; in later runs speech-to-text wrote "Good night, next.", so a comma marks a clause as a full stop marks a sentence |
| Only the cook stops a reply | Speech that isn't a command, background noise or a conversation in the room, mustn't cut the assistant off mid-step |
| The rules stay the rules | A sentence must still match the rules exactly ([decision 005](005-commands-matched-by-rules.md)); choosing which clause to try adds no guessing |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Interrupting | Slower: a reply stops once the interrupting utterance is transcribed, about 0.4-0.9 s after it ends (step 002, row 002.8), not as soon as speech starts |
| A misheard command | Gets silence, not "I can't do that yet.", so the cook can't tell it from not being heard; the page shows what was heard |
| Two modes | Text and voice answer an unknown command differently; the turn log's `source` tells them apart |

## Options rejected

| Option | Why it lost |
|---|---|
| Stricter voice detection (higher volume and confidence thresholds) | Background speech at speaking volume still passes; a quiet cook would be missed |
| A wake word before each command ("chef, next") | The strongest filter, but a new model and a new way to speak to the assistant; left for a later milestone |
| Push to talk | Not hands-free, which is the assistant's purpose |

## Revisit when

- Turn logs from real kitchens show commands missed or background speech answered.
- A wake word is planned.
