#!/usr/bin/env bash
# The Python check (AC 13 of step 001): make py-check fails on a failing test, a lint error, a
# type error or an unformatted file, passes on clean code, passes when there is no Python yet,
# and runs as part of verify-fast. Each case runs in a copy of the repo's build files.
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fails=0

# The repo's own virtual environment is reused, so no case downloads anything after the first.
export UV_PROJECT_ENVIRONMENT="$repo/.venv"
export PYTHONDONTWRITEBYTECODE=1
export MISE_TRUSTED_CONFIG_PATHS="$work"

# A fresh copy of the build files, with one clean module and its test.
fresh() {
  local d="$work/$1"
  mkdir -p "$d/probe" "$d/tests"
  for f in Makefile repo.mk mise.toml mise.lock pyproject.toml uv.lock; do
    [ -e "$repo/$f" ] && cp "$repo/$f" "$d/"
  done
  printf '"""A clean module."""\n\n\ndef double(n: int) -> int:\n    return n * 2\n' > "$d/probe/__init__.py"
  printf 'from probe import double\n\n\ndef test_double() -> None:\n    assert double(2) == 4\n' > "$d/tests/test_probe.py"
  echo "$d"
}

# expect <pass|fail> <case> <dir> [text the output must hold]
expect() {
  local want=$1 name=$2 d=$3 text=${4:-} out rc=0
  out=$(make -s -C "$d" py-check 2>&1) || rc=$?
  if [ "$want" = pass ] && [ "$rc" -ne 0 ]; then
    echo "FAIL $name: expected a pass, got exit $rc"; echo "$out" | tail -n 5; fails=$((fails + 1)); return
  fi
  if [ "$want" = fail ] && [ "$rc" -eq 0 ]; then
    echo "FAIL $name: expected a failure, got a pass"; fails=$((fails + 1)); return
  fi
  if [ -n "$text" ] && ! grep -qF -- "$text" <<<"$out"; then
    echo "FAIL $name: output doesn't name \"$text\""; echo "$out" | tail -n 5; fails=$((fails + 1)); return
  fi
  echo "ok   $name"
}

d=$(fresh clean)
expect pass "clean code passes" "$d"

d=$(fresh none)
rm -rf "$d/probe" "$d/tests"
expect pass "no Python yet passes" "$d"

d=$(fresh failing-test)
printf '\n\ndef test_broken() -> None:\n    assert double(2) == 5\n' >> "$d/tests/test_probe.py"
expect fail "a failing test fails" "$d" "test_broken"

d=$(fresh lint)
printf '"""An unused import."""\n\nimport os\n\n\ndef double(n: int) -> int:\n    return n * 2\n' > "$d/probe/__init__.py"
expect fail "a lint error fails" "$d" "F401"

d=$(fresh types)
printf '\n\ndef wrong() -> int:\n    return "text"\n' >> "$d/probe/__init__.py"
expect fail "a type error fails" "$d" "Incompatible return value type"

d=$(fresh format)
printf '\n\ndef  spaced( n:int )->int:\n    return n\n' >> "$d/probe/__init__.py"
expect fail "an unformatted file fails" "$d" "would be reformatted"

# The tests run on the Python that mise.toml pins (installed by make setup), never on whatever
# Python the computer happens to have, and uv never downloads one. A fresh environment is made
# for this case, so the interpreter is chosen the way a new clone chooses it.
pinned=$(sed -nE 's/^python = "([0-9.]+)"$/\1/p' "$repo/mise.toml")
d=$(fresh pinned)
printf 'import platform\n\n\ndef test_python_is_pinned() -> None:\n    assert platform.python_version() == "%s"\n' "${pinned:-none}" > "$d/tests/test_python.py"
if [ -z "$pinned" ]; then
  echo "FAIL the pinned Python runs the tests: mise.toml pins no python"; fails=$((fails + 1))
else
  UV_PROJECT_ENVIRONMENT="$work/pinned-venv" UV_PYTHON_DOWNLOADS=never expect pass "the pinned Python runs the tests" "$d"
fi

# The rule database is read whole before matching, so grep can't end make's output early.
rules=$(make -s -C "$repo" -pn verify-fast 2>/dev/null || true)
if grep -qE '^verify-fast:.*\bpy-check\b' <<<"$rules"; then
  echo "ok   verify-fast runs py-check"
else
  echo "FAIL verify-fast runs py-check: py-check isn't one of its prerequisites"; fails=$((fails + 1))
fi

[ "$fails" -eq 0 ]
