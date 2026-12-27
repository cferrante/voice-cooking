# 013. Speech models pinned as mise tools, installed by setup

Date: 2026-12-13

## Status

Accepted

## Decision

Each speech model file is a tool in `mise.toml` (mise's `http` backend), its URL fixed to one
published revision and its SHA-256 in `mise.lock`, so `make setup` installs it with the other
tools and CI keeps the files between runs.

Updated 2026-12-13: the page's browser library, `livekit-client`, is pinned the same way, as a
single file at a fixed version, so the page loads it from this repo's install and never from a
CDN at run time.

Updated again 2026-12-13: with LiveKit replaced ([decision 016](016-pipecat-over-websocket.md)), the LiveKit
server and `livekit-client` are no longer pinned; the page is this repo's own plain
JavaScript, so the speech model files are the only downloads pinned this way.

Updated 2026-12-27: changed in part by [032](032-one-command-to-install-and-start.md). `make setup` is no longer the
only setup command: `./cook` installs the models too, from the same pins and checksums.

## Why

| Driver | What it means for this decision |
|---|---|
| One setup command | Every tool a step adds is installed by `make setup`; the models need no second command |
| Pinned and checked | A fixed revision and a checksum in the lock: a changed or damaged file is refused, not used |
| No network at run time | The agent loads the files from disk; nothing downloads when a session starts |
| One way to pin everything | Every other tool is pinned in `mise.toml` and `mise.lock`; a model is added, checked and updated the same way |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Download | Whisper `base.en` 147.8 MB and the Piper voice 63.2 MB (Hugging Face, read 2026-12-13); `livekit-client` 2.26.3's browser build, 0.66 MB, Apache-2.0 (npm and jsDelivr, read 2026-12-13); once per machine |
| CI | The models in GitHub Actions' cache, inside its free allowance; the step measures a run with and without them |
| Upkeep | A model update is a URL change and `mise lock`, like any tool |

## Options rejected

| Option | Why it lost |
|---|---|
| A separate download script | A second setup command, which the repo's rules don't allow |
| Download on first use (the libraries' default) | Network at run time, unpinned and unchecked |
| The browser library from a CDN | Network each time the page opens, and a file the repo never checked |
| Model files in the repo, or in Git LFS | About 211 MB in history, or a paid storage quota |

## Revisit when

- mise drops or changes its `http` backend.
- CI's cache can't hold the models.
