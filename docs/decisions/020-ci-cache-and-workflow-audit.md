# 020. CI caches the pinned tools and models, saved from main only; zizmor audits the workflows

Date: 2026-12-13

## Status

Accepted; cache superseded by 022

The workflow audit stands; CI no longer keeps a cache ([decision 022](022-ci-keeps-no-cache.md)).

## Decision

CI turns on the mise action's own cache, which keeps mise's installs (the checks' tools and the
speech models) between runs, keyed on the mise files, and saves it only from runs on `main`:
a pull request's run reads that cache but never writes one. `make verify` also runs zizmor,
pinned in `mise.toml`, offline, over the workflow files.

Updated 2026-12-13: the first CI run with the models, on the step's pull request with no cache,
installed all 13 tools, the 211 MB of models included, in 8 s, and the whole job took about
60 s. The download is cheaper than the Why below assumed, so the cache is kept mainly so that
CI doesn't depend on Hugging Face being reachable; its saving is measured after the merge.

Updated again 2026-12-13: the first run on `main` saved no cache. The action saves right after
its own install unless `cache_save_post` is set, and with `install: false` it installs nothing:
`make setup` does, in a later step. CI now sets `cache_save_post: true`, so the save comes at the
end of the job, and the workflow test requires it. Pull requests still never save.

## Why

| Driver | What it means for this decision |
|---|---|
| The models are large | Each CI run downloads about 211 MB of models from Hugging Face before the speech tests (step 002, row 002.7) |
| A cache is trusted | An install read from the cache isn't checked against `mise.lock` again, so only runs on `main`, which hold reviewed code, may write it |
| No new action | The mise action, already pinned, has the cache built in; a separate cache action would be one more dependency to pin and audit |
| Workflows are code that holds credentials | zizmor finds the flaws a workflow linter doesn't: unpinned actions, credentials kept in the checkout, untrusted input in a shell step |

## Cost

| Item | Cost |
|---|---|
| Money | None: GitHub's cache storage is free within its limits for this repo's size |
| Download | zizmor 1.33.1, MIT, one binary, 10.3 MB (GitHub release, read 2026-12-13) |
| A changed pin | The key changes with the mise files, so the next run on `main` downloads everything once |
| Pull requests before the first run on `main` | Find no cache and download everything |
| Python packages | Not cached: uv downloads the agent's packages each run; measured in step 002, row 002.10 |

## Options rejected

| Option | Why it lost |
|---|---|
| No cache | Every run downloads the models, and a Hugging Face outage fails CI |
| A cache saved from every branch | A pull request could write a cache that a later run trusts |
| `actions/cache` with its own key | The same result with one more action to pin |
| zizmor online | Needs a token in CI, for audits this repo's workflows don't need yet |

## Revisit when

- CI's run time is mostly the Python packages' download.
- The repo gains workflows that release or deploy, where zizmor's online audits matter.
