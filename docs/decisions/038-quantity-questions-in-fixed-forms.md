# 038. Quantity questions are accepted in ten fixed forms

Date: 2026-12-28

## Status

Accepted

## Context

A cook asked "How much butter do I put in?" and was told "I didn't understand that question.", though the recipe lists
butter. "How many eggs?" gets the same reply.

## Decision

A quantity question is "how much" or "how many", then an ingredient, then nothing or one of four endings: "do I need",
"do I use", "do I add" and "do I put in".

## Why

| Driver | What it means for this decision |
|---|---|
| Real questions fail today | In the three runs of 2026-12-28 in [the results](../results.md), 11 of 20 quantity questions were answered. One of the nine failures was wording; eight were misheard, which [decision 039](039-ingredient-names-as-speech-hint.md) covers |
| Things that are counted | Real recipes list bay leaves, cloves and onions, which a cook asks for with "how many" |
| Rules before models ([decision 005](005-commands-matched-by-rules.md)) | The same words always get the same answer, with no model, cost or wait |
| Each form can be tested | Two openings and five endings, one of them empty, make ten forms |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Reach | "What amount of butter?" and "How much butter goes in?" still get "I didn't understand that question." |
| Background speech | A short "How many people?" gets "I didn't find that ingredient.", as "How much money?" does today |

## Options rejected

| Option | Why it lost |
|---|---|
| Any words after the ingredient | "How much butter is left in the fridge?" would be answered from the recipe, which doesn't know |
| A language model that reads the question | It belongs to milestone M3, where its answers can be measured on many recipes |
| Only the one ending that failed | "Do I use" and "do I add" ask the same thing, and would fail next |

## Revisit when

- Turn logs show another wording that cooks use often.
- A language model proposes the action, in milestone M3.
