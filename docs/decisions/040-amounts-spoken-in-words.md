# 040. Amounts are spoken in words, and never rounded

Date: 2026-12-29

## Status

Accepted

## Context

Recipes write amounts as fractions, decimals and ranges, each in several ways. Piper, which speaks the replies, misreads
many of them: "1/4" is "one slash four" and "2-3" is "two dash three". A cook who is only listening can't tell what to
measure.

## Decision

Before a reply is spoken, fixed rules put its fractions, decimals and ranges into the words a person says; an amount is
never rounded, and the page and the turn log keep the recipe's own text.

The rules match kinds of amount, not a list of values, so a new recipe needs no new entry: "5/8 teaspoon" and "45-50
minutes" are covered by the same rules as the examples here.

| Example | Spoken by Piper alone | Spoken with the rules |
|---|---|---|
| 1/4 teaspoon | "one slash four teaspoon" | "one quarter of a teaspoon" |
| 1 ½ pounds | "one a half pounds" | "one and a half pounds" |
| 0.5 teaspoon | "zero point five teaspoon" | "half a teaspoon" |
| 2-3 minutes | "two dash three minutes" | "two to three minutes" |
| 0.33 cup | "zero point three three cup" | The same: 0.33 is close to one third, but not equal to it |
| 350°F, 12-inch | "three hundred fifty degrees F", "twelve inch" | The same: already right |

## Why

| Driver | What it means for this decision |
|---|---|
| Only amounts the recipe gives | A decimal is spoken as a fraction only when the two are equal. "One third" for 0.33 would be an amount the recipe doesn't give ([decision 005](005-commands-matched-by-rules.md)) |
| A cook can check what was heard | The page shows the amount as the recipe writes it, and the log holds the same text |
| Whole numbers are already right | They stay as digits: Piper makes the same sounds for "2" and "two" |
| The same words every time | The rules are fixed and have no input or output, so each form is tested without a speech model |

Measured 2026-12-29: of the sounds that Piper makes for 22 forms with the rules, none has "slash", "dash" or "point".

## Cost

| Item | Cost |
|---|---|
| Money and downloads | None |
| Time | About 0.01 ms for the slowest of the built-in recipe's lines and one longer ingredient line, measured 2026-12-29 on Ubuntu 26.04, x86-64, 8 cores |
| Decimals that aren't equal to a common fraction | "0.33 cup" is right but awkward to hear |
| Forms the rules don't know | They are spoken as Piper reads them, such as "11/16" or "350°F-375°F" |
| One language | The words are English, as are the recipe questions the assistant accepts |

## Options rejected

| Option | Why it lost |
|---|---|
| Leaving it to Piper | It misreads most of these forms, as the table above shows |
| Rounding a decimal to the nearest fraction | It sounds better, but the cook would hear an amount that isn't in the recipe |
| Changing the recipe's text when it is loaded | The page and the log would no longer show what the recipe says |

## Revisit when

- Another speech engine is chosen: how it reads whole numbers, temperatures and sizes has to be checked again.
- The recipe check finds a kind of amount in real recipes that the rules don't know. A new kind needs a rule and a test;
  this record changes only if the decision does.
