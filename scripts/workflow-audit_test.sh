#!/usr/bin/env bash
# The workflow audit (step 002, row 002.10, decision 020): zizmor, pinned in mise.toml, runs
# offline in make verify; it passes this repo's workflows and fails one with known flaws.
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fails=0

ok() { echo "ok   $1"; }
fail() {
  echo "FAIL $1"
  fails=$((fails + 1))
}

if grep -q '^zizmor = "' "$repo/mise.toml"; then ok "zizmor is pinned in mise.toml"; else fail "zizmor is pinned in mise.toml"; fi

if grep -q 'zizmor --offline' <<<"$(cd "$repo" && make -n verify 2>/dev/null)"; then
  ok "make verify runs zizmor offline"
else
  fail "make verify runs zizmor offline"
fi

# CI keeps no cache (decision 022): make setup installs every tool from mise.lock on each run,
# and nothing restored from a cache skips that check. The mise action caches only what it
# installs itself, so a cache would also need a second installer.
ci="$repo/.github/workflows/ci.yml"
if grep -q '^          cache: false$' "$ci" && ! grep -q 'cache_save' "$ci"; then
  ok "CI keeps no cache"
else
  fail "CI keeps no cache"
fi

# A merge rule finds a check by its name alone. A job with no name of its own reports as its key,
# so the check is called verify and a display name can't change it (step 004, row 004.3).
if grep -q '^  verify:$' "$ci" && ! grep -q '^    name:' "$ci"; then
  ok "the CI check is called verify"
else
  fail "the CI check is called verify"
fi

zizmor=$(cd "$repo" && mise which zizmor 2>/dev/null) || zizmor=
if [ -z "$zizmor" ]; then
  fail "zizmor is installed (run make setup)"
else
  ok "zizmor is installed"
  # Through the make target itself, so a target that hid zizmor's failure would fail here.
  if make -C "$repo" --no-print-directory workflow-audit >"$work/own.out" 2>&1; then
    ok "this repo's workflows pass"
  else
    fail "this repo's workflows pass"
    cat "$work/own.out"
  fi

  # A workflow with two known flaws: an action by tag instead of commit, and the checkout's
  # credentials left on disk for every later step.
  mkdir -p "$work/flawed/.github/workflows"
  cat >"$work/flawed/.github/workflows/ci.yml" <<'YAML'
name: flawed
on: [pull_request]
permissions: {}
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - run: echo hello
YAML
  if make -C "$repo" --no-print-directory workflow-audit WORKFLOW_DIR="$work/flawed/.github/workflows" >"$work/flawed.out" 2>&1; then
    fail "a flawed workflow fails"
  else
    ok "a flawed workflow fails"
  fi
  for rule in unpinned-uses artipacked; do
    if grep -q "$rule" "$work/flawed.out"; then ok "it names $rule"; else fail "it names $rule"; fi
  done
fi

[ "$fails" -eq 0 ]
