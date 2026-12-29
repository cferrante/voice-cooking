# 034. A Mac check runs beside the Linux one

Date: 2026-12-27

## Status

Accepted

## Context

The README will say that the assistant runs on Apple-chip Macs, but every check runs on Linux. Faults that only a Mac
shows, such as `stop` leaving the agent running, pass there unseen.

## Decision

On every pull request, a GitHub-hosted Mac with an Apple chip and macOS 26 installs with `./cook`, starts and stops
the assistant, then runs `make setup` and `make verify`, and a pull request merges only when this check and
the Linux one both pass.

Updated 2026-12-29: changed in part by [041](041-merges-dont-wait-for-a-mac.md). A merge needs only the Linux check, and the Mac
check is left out when only documents change.

## Why

| Driver | What it means for this decision |
|---|---|
| A claim is checked | "Runs on a Mac" is tested on a Mac at every change, not only once |
| The first install is checked | The check starts from a Mac without this repo's tools, as a new person does |
| No Mac is needed to work on the repo | The faults are found from a Linux computer |
| The commit that merges is the one checked | It runs on pull requests, not again on `main` |

## Cost

| Item | Cost |
|---|---|
| Money | None: GitHub's standard runners, Macs included, are free for public repositories (GitHub's billing page, read 2026-12-27) |
| Time | A pull request waits for the slower of the two checks. Measured on the first one that ran both, 2026-12-27: 188 s on the Mac and 178 s on Linux |
| Download | About 435 MB for `./cook`, then the developers' tools, on every run, since CI keeps no cache ([decision 022](022-ci-keeps-no-cache.md)) |
| What it can't show | No person speaks and there is no real microphone, so hearing a cook on a Mac stays a manual check |

## Options rejected

| Option | Why it lost |
|---|---|
| Linux only, with a note in the README | Setup would still fail on a Mac. One person got an earlier version running there, but only by installing the speech models by hand |
| A Mac run once, by hand | True that day only: the next change to setup or start could break it unseen |
| Only when setup, start or stop changes | A new package or tool can break a Mac too, and a check that sometimes doesn't report can't be required for a merge |
| Intel Macs as well | A second Mac run each time, and each package would need an Intel build too |

## Revisit when

- GitHub's Mac runners stop being free for public repositories.
- It fails for reasons outside this repo often enough to delay merges.
- GitHub retires the macOS 26 runner.
