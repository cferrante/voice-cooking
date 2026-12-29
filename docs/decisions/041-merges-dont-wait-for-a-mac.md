# 041. Merges don't wait for a Mac

Date: 2026-12-29

## Status

Accepted

## Context

[Decision 034](034-mac-check-beside-linux.md) lets a pull request merge only when the Mac check passes, and GitHub doesn't
always have a Mac to run it. On 2026-12-29 one run failed after 15 minutes because no Mac had come, for a change of four
pages. The next run waited 9 minutes, until a new push replaced it.

## Decision

A merge needs only the Linux check; the Mac check runs beside it when a pull request changes more than documents, and holds the
merge only when it ran and failed.

| The Mac check | What happens |
|---|---|
| Passed | Merge |
| Left out, because only documents changed | Merge |
| Still waiting for a Mac, or failed because none came | Merge once the Linux check has passed. The result is read when it comes, and a fault is fixed in a new pull request |
| Ran and failed | Don't merge: fix it first |

Documents are pages (`*.md`) and the pictures in `docs/images/`. GitHub enforces the Linux check, with a rule on `main` that also
refuses a forced push and a deletion. The Mac's part is a rule for people, in
[the contributing guide](../../CONTRIBUTING.md#pull-requests).

## Why

| Driver | What it means for this decision |
|---|---|
| Work doesn't stop for a computer nobody here controls | A missing Mac is no sign of a fault |
| A page can't break a Mac | The tests that compare pages with the program run on Linux |
| "Runs on a Mac" stays checked | Every change to code, a script, a package or a workflow still asks for a Mac |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| A Mac fault can reach `main` | When a merge didn't wait, the fault is found afterwards, and `main` has it until the fix |
| A step that people have to remember | GitHub doesn't stop a merge when the Mac check ran and failed |
| Time | One more short job on Linux, which reads the names of the changed files |

## Options rejected

| Option | Why it lost |
|---|---|
| Requiring both checks | A merge waits for as long as GitHub has no Mac |
| Requiring both, and leaving the Mac out for documents only | A change to code would still wait |
| No Mac check | Faults that only a Mac shows would go unseen again |
| GitHub's own filter by path | The check then never reports on the pull request, which looks the same as one that is still to come |

## Revisit when

- A fault that only a Mac shows reaches `main`.
- GitHub has a free Mac within minutes, every time, for a month.
