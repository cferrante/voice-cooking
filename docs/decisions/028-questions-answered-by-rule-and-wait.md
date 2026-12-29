# 028. Fixed rules decide which questions get a reply, and that reply waits its turn

Date: 2026-12-24

## Status

Accepted

## Context

By voice, a cook who asks a question the rules don't know hears nothing, and can't tell that from not
being heard ([decision 019](019-voice-answers-commands-only.md)). Background speech, talk in the room that
isn't meant for the assistant, holds questions too, and it must stay almost unanswered.

## Decision

A question that seems meant for the assistant gets a short, true reply, which never interrupts another.

| Point | Decision | Why, and what it costs |
|---|---|---|
| Which speech counts as a question | A clause that starts with a question word and holds "I" or the name of one of the recipe's ingredients. The reply: "I didn't understand that question." | It answers most of a cook's questions and few background ones (compared below). "How hot should the pan be?" still gets silence |
| "How much" of something that isn't a listed ingredient | "I didn't find that ingredient.", if it holds "I" or has at most two words after "how much" | "How much flour?" gets the reply and "How much does it cost?" doesn't. Neither does "How much all purpose flour?" |
| "How much" that names nothing: a verb, "longer" or "time" comes straight after it | Treated as any other question, by the first row | "How much do I put in?" gets "I didn't understand that question.", since no ingredient was looked for. "How much longer do I cook it?" gets the same. "How much is that?" and a bare "How much longer?" get silence |
| "How much" that names a listed ingredient in a form the rules can't read | "I didn't understand that question." | A cook who asks "How much butter do I put in?" isn't told that butter is missing. "How much peanut butter?" gets the same reply, which is vague but true |
| A reply is already playing | The question's reply waits, and only the newest one is kept. A command or the timer's end drops it; its turn is still logged, with an empty reply | Background speech can't cut a step short. A cook who asks during a reply waits for it to end |
| By voice, a command and a question together | Only the command is answered | "Next. How much flour?" moves to the next step. The question goes unanswered |

The question words are "how", "what", "when", "which", "who", "where", "why", "can", "do", "should" and
"is".

Text mode uses the same rules for questions. A typed line is still a command only when the whole line is
one ([decision 019](019-voice-answers-commands-only.md)). So "Next. How much flour?", typed as one line,
gets the question's reply and stays on the same step. A line that is neither still gets "I can't do that
yet." The rest of decision 019 holds.

Updated 2026-12-28: changed in part by [037](037-ingredients-found-in-their-lines.md), which says which words of an
ingredient line mark a question as meant for the assistant, and by [038](038-quantity-questions-in-fixed-forms.md),
which answers "How much butter do I put in?" and "How many eggs?".

## Why

Three rules were compared by script on 2026-12-24, on 43 sentences written for the purpose: 24 a cook
might ask and 19 that might be heard in the background.

| Rule | Cook's questions answered (more is better) | Background questions answered (fewer is better) |
|---|---|---|
| A. Starts with "how", "what", "when" or "which", and holds "I" or an ingredient | 13 of 24 | 5 of 19 |
| B. Starts with any question word | 23 of 24 | 19 of 19 |
| **C. Starts with any question word, and holds "I" or an ingredient (chosen)** | **19 of 24** | **5 of 19** |

C answers more of the cook's questions than A, and no more background ones. B answers every background
question. The sentences show how the rules differ; they don't measure how often either kind of
question happens.

The words are matched exactly, with no model and no closest match
([decision 005](005-commands-matched-by-rules.md)).

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Questions still met with silence | 5 of the 24, among them "Is it ready yet?" and "So how many eggs do I use?", which starts with "so" |
| Replies nobody asked for | 5 of the 19, among them "How do I look?". A short "How much money?" gets one too |

## Options rejected

| Option | Why it lost |
|---|---|
| Rules A and B | The comparison above |
| An ingredient's name as the only sign of a question | "How long do I cook it for?" and "How much flour?" get silence |
| A reply to every "how much" | "How much does it cost?", said to someone else in the room, gets one |
| A name said before each question | The strongest filter, but a new way to speak to the assistant, and a misheard name loses a good question |

## Revisit when

- Ten minutes of background speech (simulated with a television), with nobody speaking to the assistant, gets more than two replies, a
  command heard by mistake included.
- A turn log in which a person has marked who each turn was meant for shows cooks' questions often met
  with silence.
- The assistant can answer questions in the cook's own words.
