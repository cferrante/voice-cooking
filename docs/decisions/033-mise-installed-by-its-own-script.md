# 033. The repo holds mise's own install script

Date: 2026-12-27

## Status

Accepted

## Context

Every tool and speech model is pinned through mise ([decision 013](013-models-pinned-as-mise-tools.md)), so
`./cook` ([decision 032](032-one-command-to-install-and-start.md)) can't install anything until mise is there. Someone
trying the assistant may not have it, or may have a version that can't read this repo's lock file.

## Decision

The repo holds the script that `mise generate install-script` writes, as `bin/mise`, and `./cook` always runs mise
through it, at the version it fixes: 2026.12.17, the one CI uses.

## Why

| Driver | What it means for this decision |
|---|---|
| Nothing to install first | The script downloads mise the first time and runs it. Tried 2026-12-27 on Linux in an empty home folder, with `curl` and with only `wget`: about 2 s the first time, 0.01 s after. It also works on a Mac, in the check of [decision 034](034-mac-check-beside-linux.md) |
| Checked before it runs | The script holds the version and a SHA-256 for each system, Apple-chip Macs included |
| Any mise already installed doesn't matter | An older mise may not read a lock file that a newer one wrote (a note in Mealie's `mise.toml`, read 2026-12-27, which helped here). This repo depends on its lock file, so it fixes the version too |
| No known security notice | 2026.12.17 is the first version that fixes the two notices mise published on 2026-12-24 (GHSA-88vw-p7pp-r9v8 and GHSA-6mpx-394w-6p3x). This repo uses neither feature they are about |
| Not our code | mise writes the script and documents it for this use, so there is no installer to write or maintain here |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Licence | MIT (GitHub, read 2026-12-27) |
| Download | 60 to 65 MB on a Mac and 57 to 79 MB on Linux, by archive type (mise 2026.12.17, GitHub releases, read 2026-12-27) |
| Disk | About 240 MB unpacked on Linux, measured 2026-12-27 |
| In the repo | A generated file of about 570 lines, 25 KB. Only the comment at its top is added by hand: how to update it, and one lint warning turned off |
| Upkeep | Updating mise means generating the script again and changing CI's version with it. A test fails when the two differ |

## Options rejected

| Option | Why it lost |
|---|---|
| Ask the person to install mise first | A good fit for developers, who also run the checks through it. `./cook` is also for people who only want to try the assistant, and for them it is one more thing to install |
| Run mise's installer from the web in `./cook` | It fetches whatever is newest that day, with nothing in this repo to check it against |
| Use an installed mise when there is one | Two cases to test, and an older version may fail on the lock file |
| Download Python, uv and the models without mise | A second list of addresses and checksums to keep equal to `mise.lock` |

## Revisit when

- A security notice affects the version fixed here.
- A tool that proposes updates is added to the repo.
- mise stops offering the script, or the script stops running with the `bash` that macOS has.
- The assistant no longer needs mise to install its tools or models.
