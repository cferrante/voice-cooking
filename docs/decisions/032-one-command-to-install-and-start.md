# 032. One command, ./cook, installs and starts the assistant

Date: 2026-12-27

## Status

Accepted

## Context

A person who only wants to try the assistant has to install `make`, `jq` and mise, run `make setup`, which also
installs the developers' tools, and then type a long start command. On a Mac, `make setup` refuses the `make`
and `bash` that macOS has, so it stops before it installs anything.

## Decision

A script in the repo, `./cook`, installs what a session needs and starts the assistant, and `./cook stop` stops it.
The same command works on Linux and on a Mac with an Apple chip. It needs only `bash`, and
`curl` or `wget` to download with, which come with both systems, so nobody has to install `make` or anything else first.

People who change the code still use `make setup`. This step makes it work on a Mac too, once a newer `make` and
`bash` are installed with Homebrew, which `CONTRIBUTING.md` explains. Removing that extra install is the next change: the step
tries every check on a Mac without them, and records what it would take.

## Why

| Driver | What it means for this decision |
|---|---|
| Few commands | One to install and start, the same one to start again, and one to stop. A new person should be cooking within 15 minutes ([roadmap](../roadmap.md), M2) |
| Works with what each system has | macOS has an older `bash` than Linux, so the script uses only what both versions understand |
| No surprise download | Before it downloads anything, it lists each part with its size, about 435 MB in all on a Mac, and asks. The list shows that the speech models are the largest part and that this repo is only about 1 MB |
| A download with a reason | The speech models run on the person's computer ([decision 010](010-local-speech-in-process.md)), so a session needs no account and no network, costs nothing, and sends no one's voice away. Development and tests cost nothing per run either. `./cook` says this in one line beside the sizes |
| Only what a session needs | The linters, test tools and security scanners stay out |
| One set of versions | It installs from the same `mise.lock` and `uv.lock` as `make setup`, and uses the same shared folders, so the two can't differ and nothing is downloaded twice |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| A rule changes | `AGENTS.md` says that no step adds a separate setup command. It will say that `./cook` installs only a part of what `make setup` installs, from the same lock files. [Decision 013](013-models-pinned-as-mise-tools.md) gave one setup command as a reason, and gets a note |
| Upkeep | A new tool that a session needs is added to the list `./cook` installs. A test compares that list with what a session uses |
| Files left behind | Deleting the repo leaves the files in the shared folders, so the README says how to remove them |
| Developers on a Mac | One Homebrew command and a `PATH` line before `make setup`, until the build no longer needs `make` |
| Two ways to start | `./cook` runs `python -m voice start` ([decision 014](014-voice-control-in-python.md)), so there is one piece of start and stop code |

## Options rejected

| Option | Why it lost |
|---|---|
| `make setup` for everyone | On a Mac it needs a newer `make` and `bash` from Homebrew first, and it installs tools that a session never uses |
| Replace `make` for developers in the same step | The checks may need the newer `bash` as well, which only a run on a Mac can show. That is tried first, so people who run the assistant don't wait for it |
| A mise task, `mise run cook` | It matches Mealie's own tasks, and this repo's checks already run that way ([decision 004](004-python-tooling-like-mealie.md)). For someone new, though, mise has to be there first, and by default it installs every pinned tool before a task can state the size (tried 2026-12-27, mise 2026.12.6) |
| A container image | The person needs a container system first, and the download isn't smaller: it holds the same models and packages |
| Downloads inside the repo's folder | Deleting the folder would remove everything, but files already installed would be downloaded again, and it needs settings of its own |
| Starting without asking | Fewer keys to press, but 435 MB is too much to download unannounced |

## Revisit when

- A hosted speech model is added as a choice. The local models could then be the fallback when the network or the service
  fails, and `./cook` could download them only for people who want that.
- People who change the code get a setup command that needs no `make`: `./cook` may then be a part of it.
- The assistant is offered as an installed program, not run from a copy of the repo.
- People who already run Mealie in a container ask to run the assistant beside it.
