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

# The cache CI reads is written only by runs on main: an install read from it isn't checked
# against mise.lock again, so a pull request mustn't be able to plant one.
ci="$repo/.github/workflows/ci.yml"
if grep -q '^          cache: true$' "$ci" && grep -qF "cache_save: \${{ github.ref == 'refs/heads/main' }}" "$ci"; then
  ok "CI caches the installs, saved from main only"
else
  fail "CI caches the installs, saved from main only"
fi
# The action installs nothing itself (make setup does, in a later step), so it must save in its
# post step: saved right after its own install, the cache would hold nothing.
if grep -q '^          cache_save_post: true$' "$ci"; then
  ok "CI saves the cache after make setup has installed the tools"
else
  fail "CI saves the cache after make setup has installed the tools"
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
