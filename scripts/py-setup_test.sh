#!/usr/bin/env bash
# make setup installs the agent's Python packages from uv.lock (AC 11 of step 002), so the
# first start of the agent downloads nothing. Runs make setup in a fresh copy of the repo, then
# imports the voice libraries with the copy's own interpreter, outside uv. Setup also names no tool
# as deprecated (step 004, row 004.2).
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
# Beside uv's cache, on its filesystem, so the copy's .venv is linked from the cache, not copied.
cache_home=${XDG_CACHE_HOME:-$HOME/.cache}
mkdir -p "$cache_home"
work=$(mktemp -d -p "$cache_home" voice-cooking-setup-test.XXXXXX)
trap 'rm -rf "$work"' EXIT
fails=0

ok() { echo "ok   $1"; }
fail() {
  echo "FAIL $1"
  fails=$((fails + 1))
}

# The tracked files as they are in the working tree: what a clone of this change holds.
(cd "$repo" && git ls-files -z | xargs -0 cp --parents -t "$work")

if (cd "$work" && MISE_TRUSTED_CONFIG_PATHS="$work" make setup >"$work/setup.out" 2>&1); then
  ok "make setup passes in a fresh copy"
else
  fail "make setup passes in a fresh copy"
  tail -5 "$work/setup.out"
fi

# A deprecated tool still installs, so only setup's own output says that a pin needs a decision
# (decision 026).
if grep -i 'deprecated' "$work/setup.out"; then
  fail "make setup warns of no deprecated tool"
else
  ok "make setup warns of no deprecated tool"
fi

if "$work/.venv/bin/python" -I -c "import fastapi, faster_whisper, piper, pipecat, uvicorn" 2>"$work/import.err"; then
  ok "the agent's packages are installed by make setup"
else
  fail "the agent's packages are installed by make setup"
  tail -1 "$work/import.err"
fi

[ "$fails" -eq 0 ]
