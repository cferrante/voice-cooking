# 047. Speech counts after 0.064 seconds

Date: 2026-12-30

## Status

Accepted

## Context

Voice detection accepts speech only once it has stayed at or above the [volume limit](../glossary.md#volume-limit) for a set time. That time was the
framework's default, 0.2 seconds, never checked against short commands. "Back" was often missed.

## Decision

Speech counts after 0.064 seconds, two of the detector's readings. The volume limit stays at 0.6 ([decision 030](030-volume-limit-from-real-microphone.md)).

## Why

Measured 2026-12-30 on recordings of one person with wired earphones: 50 commands in five runs, in silence and over a
reply, then one minute of background sound. The same recordings were replayed at each setting.

| Time needed | Volume limit | Right, of 50 | "Back", of 10 | False starts in the minute |
|---|---|---|---|---|
| 0.2 s | 0.6 | 39 | 2 | 8 |
| 0.13 s | 0.6 | 41 | 5 | 8 |
| 0.1 s | 0.6 | 44 | 8 | 8 |
| **0.064 s** | **0.6** | **46** | **9** | **8** |
| 0.1 s | 0.5 | 46 | 10 | 7, longer in total |

| Driver | What it means for this decision |
|---|---|
| Short commands are short | "Back" stayed over the limit for 0.10 to 0.16 seconds when it was missed |
| Only a command stops a reply | A false start costs some work, not a reply cut short ([decision 019](019-voice-answers-commands-only.md)) |
| One change at a time | A lower volume limit gave no better total, and would reopen [decision 030](030-volume-limit-from-real-microphone.md) |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| False starts | None extra in one minute, with one television. The 8 stretches lasted 14.0 seconds in all, in place of 12.8. A noisier kitchen may give more, each one turned into text for nothing |
| Timers | Sound taken for speech can hold back an announcement, for 5 seconds at most ([decision 043](043-timer-ends-wait-their-turn.md)) |

## Options rejected

| Option | Why it lost |
|---|---|
| Keep 0.2 seconds, and tell cooks to say longer words | "Next" and "back" are the words a cook says most |
| 0.1 seconds with the limit at 0.5 | The same total, and it lets in quieter background sound |
| 0.032 seconds, one reading | A single click would count. Not measured |
| Echo cancellation off | 9 of 10 over a reply in place of 7, with earphones. Through speakers the assistant could hear itself. Taken up later for earphones only: [decision 048](048-a-choice-for-earphones.md) |

## Revisit when

- Turn logs show background speech answered more often than [decision 028](028-questions-answered-by-rule-and-wait.md) allows.
- The voice detection model or the framework changes.
- A check with another person or microphone hears fewer than 8 commands in 10.
