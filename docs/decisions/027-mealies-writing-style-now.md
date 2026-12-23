# 027. Mealie's writing style for commits, pull requests and comments, adopted now

Date: 2026-12-23

## Status

Accepted

## Context

[Decision 002](002-mealie-conventions-when-needed.md) held back Mealie's writing style until more than one
person regularly opens or reviews pull requests. A language model drafts most of the commit messages
and pull requests here, and a person reviews each one before it is used. Mealie's rules for such text
already apply to a first pull request there.

## Decision

Commit messages and pull requests follow the writing style in Mealie's contribution guide from step 004
on; text that a language model writes uses its subset of ASD-STE100 Simplified Technical English. Code
comments, whoever writes them, follow the guide's two rules for comments: nothing about what changed or
when, and no comment on code that is clear without one.

## Why

| Driver | What it means for this decision |
|---|---|
| The assistant may be offered to Mealie ([decision 001](001-build-on-mealie.md)) | Text written this way moves there without being rewritten |
| Long sentences are hard to read once | In the commit messages on `main`, 55% of 262 sentences are longer than 20 words (counted by script, 2026-12-23) |
| The comments are close already | Of 519 comment lines, docstrings not counted, 3 hold a date and 13 name a step or a plan row (counted by script, 2026-12-23). No plan row is named in the code any more; the rest change when their code does |
| The trigger was set for tooling | A check in CI costs setup and upkeep, so it can wait for a second person. A writing rule costs neither |

Source: `CONTRIBUTING.md` ("Writing Style") and `.github/pull_request_template.md` on Mealie's
`mealie-next` branch, read 2026-12-23.

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Checking | By the person who reviews each text: no tool here checks it. No text claims to meet the full standard |
| Two differences from Mealie's rules | Mealie asks for the standard's approved words; here it is plain, common words, since the word list isn't at hand. A test's comment also names the acceptance criterion it checks, so a reader can trace the test to its spec |
| Two styles in the history | Commits before step 004 keep theirs, since a rewrite would change the IDs that plans cite |

## Options rejected

| Option | Why it lost |
|---|---|
| Wait for the trigger in decision 002 | Every commit until then would be written in a style Mealie doesn't take |
| Apply it to every document | Rewriting the decision records and three finished steps is a large change for little gain |
| Apply it to people as well | Mealie asks people only to write naturally and directly |

## Revisit when

- The assistant is no longer meant to be offered to Mealie.
- Mealie changes or drops the rule.
- Text in this style is misread, or reads worse than plain writing.
- Review keeps finding the same slip: a check in code for that rule, sentence length first, then pays off.
