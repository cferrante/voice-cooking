# 022. CI keeps no cache: make setup installs every tool from mise.lock on each run

Date: 2026-12-13

## Status

Accepted

## Decision

CI turns the mise action's cache off. `make setup` installs every pinned tool and model from
`mise.lock`'s checksummed downloads on every run, as it does on a clean clone. This replaces
the cache of [decision 020](020-ci-cache-and-workflow-audit.md); its workflow audit stays.

## Why

| Driver | What it means for this decision |
|---|---|
| The download is cheap | Measured on the first CI run with the models, with no cache: `make setup` installed all 13 tools, the 211 MB of models included, in 8 s; the whole job took about 60 s |
| A cache is a trusted shortcut | An install restored from the cache isn't checked against `mise.lock` again. Without a cache, every install on every run is |
| The action caches only its own installs | Read in the pinned action's source (mise-action v5.6.0, `src/index.ts`): the save, deferred or not, happens only when the action installs. Here `make setup` installs, so two settings that looked right (`cache_save`, then `cache_save_post`) saved nothing, on two runs on `main` |
| Fewer moving parts | A working cache needed a second installer in CI, the action beside `make setup`, and a save that can be seen only after a merge |

## Cost

| Item | Cost |
|---|---|
| Time | About 8 s of downloads per CI run (measured 2026-12-13) |
| An outage | While Hugging Face, which serves the models, can't be reached, CI fails; the run is repeated later |
| Money | None: public downloads; the job's minutes are unchanged within GitHub's free allowance |

## Options rejected

| Option | Why it lost |
|---|---|
| Keep 020's cache, with the action installing (`install: true`) | It works, and saves about 8 s a run, for a trusted cache and a second installer |
| `actions/cache` after `make setup` | One more action to pin and audit, for the same 8 s |

## Revisit when

- `make setup` in CI takes a minute or more, or the models grow past about 1 GB.
- Hugging Face outages fail CI more than rarely.
