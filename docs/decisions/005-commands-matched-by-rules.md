# 005. Commands matched by fixed rules, with no language model

Date: 2026-12-12

## Status

Accepted

## Decision

The cook's words are matched to an action by a fixed phrase table and one "how much" pattern;
code alone changes the session, and nothing is guessed.

Updated 2026-12-24: changed in part by [028](028-questions-answered-by-rule-and-wait.md). A question that
the rules can't answer gets one of two replies of its own, "I didn't find that ingredient." or "I didn't
understand that question.", in place of "The recipe doesn't say" and, for some, "I can't do that yet."

Updated 2026-12-28: changed in part by [038](038-quantity-questions-in-fixed-forms.md). The one "how much" pattern
becomes ten fixed forms, "how many" included.

## Why

| Driver | What it means for this decision |
|---|---|
| Four commands | "next", "back", "repeat" and "how much X?" are short and known in advance; rules match them exactly |
| No made-up answers | An answer comes from the recipe's own lines, or the reply says the recipe doesn't say |
| One step per command | A misheard or repeated word can never move two steps |
| Testable and free | Same input, same output; tests need no model, network or cost, and a turn takes microseconds |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Reach | Words outside the table get "I can't do that yet."; cooks must use the listed forms |

## Options rejected

| Option | Why it lost |
|---|---|
| A language model choosing actions now | Slower, not repeatable, harder to test, and a model or service to run, for four commands rules already match |
| Fuzzy or closest-match matching | Guesses: "butt" would answer for "butter" |

## Revisit when

- Turn logs show cooks' commands falling outside the table often enough to matter.
- A question needs an answer the rules can't match; then a model may propose an action, and
  code still decides.
