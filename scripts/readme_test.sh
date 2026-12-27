#!/usr/bin/env bash
# The README stays short enough to take in at once, and starts with what a new reader needs: what the
# assistant looks like and the command that runs it (step 007, AC 19).
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
page=${1:-$repo/README.md}
fails=0

check() { # check <what> <command...>
  local what=$1
  shift
  if "$@"; then echo "ok   $what"; else
    echo "FAIL $what"
    fails=$((fails + 1))
  fi
}

lines=$(wc -l <"$page")
start=$(sed -n '1,40p' "$page")
picture=$(sed -nE 's/.*(<img src="|!\[[^]]*\]\()([^")]+).*/\2/p' <<<"$start" | sed -n 1p)
check "the README has at most 90 lines (it has $((lines)))" test "$lines" -le 90
check "./cook is in its first 40 lines" grep -q '^\./cook$' <<<"$start"
check "a picture that exists is in its first 40 lines (${picture:-none})" test -n "$picture" -a -f "$repo/$picture"

[ "$fails" -eq 0 ]
