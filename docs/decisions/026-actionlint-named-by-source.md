# 026. actionlint stays the workflow linter, named by its source

Date: 2026-12-23

## Status

Accepted

## Context

`make setup` warned that actionlint is deprecated. The notice comes from the tool registry of mise,
which recommends jactionlint, a fork of actionlint by mise's own maintainer. actionlint itself isn't
withdrawn.

## Decision

The workflow lint keeps actionlint 1.7.12, pinned as `aqua:rhysd/actionlint`, the project it comes
from, instead of by the registry's short name.

## Why

| Driver | What it means for this decision |
|---|---|
| The lint works | actionlint 1.7.12 reads this repo's workflow in `make verify` and in CI, and still fails a flawed one (checked 2026-12-23) |
| The same file as before | The new name resolves to the same download and SHA-256 in `mise.lock`; only the name changes |
| A warning should mean something | A notice printed on every setup teaches people to skip the output; the setup test now fails on one |
| The fork is young | jactionlint's repository dates from 2026-10-05 and was at 3.1.0 by 2026-12-18 (GitHub, read 2026-12-23), so its behaviour may still move |

## Cost

| Item | Cost |
|---|---|
| Money | None: both are MIT licensed |
| Age | actionlint's last release is from 2026-03-30 and its last commit from 2026-04-19 (GitHub, read 2026-12-23). A newer workflow feature may be reported as an error |
| A quieter setup | The registry's notice is no longer shown, so the signals below have to be watched instead |

## Options rejected

| Option | Why it lost |
|---|---|
| jactionlint | Actively maintained, with fixes actionlint lacks, but under three months old. Its added security rules overlap with zizmor, which already audits the workflows ([decision 020](020-ci-cache-and-workflow-audit.md)) |
| Keep the short name and explain the warning in the README | Every new person still meets a warning in the first command they run |

## Revisit when

- actionlint reports a valid workflow in this repo as an error, or misses a feature the repo uses.
- actionlint has had no release by 2027-03-30, a year after its last.
