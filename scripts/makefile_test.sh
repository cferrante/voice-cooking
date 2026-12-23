#!/usr/bin/env bash
# The Makefile's own behaviour (step 004, row 004.1): it refuses a make or bash too old to stop
# at a failing command, runs with the tools a Mac has, and stops on a file or folder it can't
# read. Each case is a scratch folder holding the Makefile alone, with stand-ins for the tools
# of another system first on the PATH, so no Mac is needed.
# shellcheck disable=SC2016 # the stand-in scripts are single-quoted on purpose
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'chmod -R u+rwX "$work"; rm -rf "$work"' EXIT
unset MAKEFLAGS MFLAGS MAKELEVEL # make test-shell runs this file; its flags aren't these cases'
fails=0

# A script at $1 with the lines in $2, runnable.
script() {
  mkdir -p "$(dirname "$1")"
  printf '%s\n' "$2" >"$1"
  chmod +x "$1"
}

# A new scratch folder in $d: the Makefile and one passing test.
folder() {
  d=$(mktemp -d -p "$work")
  cp "$repo/Makefile" "$repo/.shellcheckrc" "$d/"
  script "$d/scripts/a_test.sh" $'#!/usr/bin/env bash\necho "ok   a"'
}

# Runs make in $d with the stand-ins in $d/stub first; keeps its output and exit code.
run() {
  code=0
  out=$(cd "$d" && PATH="$d/stub:$PATH" make -s "$@" 2>&1) || code=$?
}

# expect NAME pass|stop TEXT: how the last run ended, and what it said.
expect() {
  local got=pass
  [ "$code" -eq 0 ] || got=stop
  if [ "$got" = "$2" ] && grep -qF -- "$3" <<<"$out"; then
    echo "ok   $1"
  else
    echo "FAIL $1: wanted $2 and \"$3\", got exit $code: ${out//$'\n'/ | }"
    fails=$((fails + 1))
  fi
}

# The tools as a Mac has them: each refuses the flags only the GNU one has, and nproc is absent.
mac_tools() {
  script "$d/stub/find" $'#!/bin/bash\nfor a; do [ "$a" != -printf ] || { echo "find: -printf: unknown primary" >&2; exit 1; }; done\nexec /usr/bin/find "$@"'
  script "$d/stub/xargs" $'#!/bin/bash\nfor a; do case $a in -d | -r) echo "xargs: illegal option $a" >&2; exit 1 ;; bash) break ;; esac; done\nexec /usr/bin/xargs "$@"'
  script "$d/stub/nproc" $'#!/bin/bash\nexit 127'
  script "$d/stub/sysctl" $'#!/bin/bash\n[ "$*" = "-n hw.ncpu" ] && echo 3'
  script "$d/stub/uname" $'#!/bin/bash\necho Darwin'
}

# Too old: make before 3.82 has no oneshell feature and ignores .SHELLFLAGS; bash before 5.
folder
run .FEATURES= lint
expect "an old make is refused, with the command that installs a newer one" stop "brew install make"
folder
script "$d/stub/bash" $'#!/bin/sh\ncase $* in *BASH_VERSINFO*) echo 3 ;; *) exec /bin/bash "$@" ;; esac'
run lint
expect "an old bash is refused, with the command that installs a newer one" stop "brew install bash"
folder
run lint test-shell
expect "a current make and bash are accepted" pass "ok   scripts/a_test.sh"

# A Mac's tools.
folder
mac_tools
run test-shell
expect "with a Mac's tools, the tests run" pass "ok   scripts/a_test.sh"
folder
mac_tools
script "$d/top_test.sh" $'#!/usr/bin/env bash\necho "FAIL x"; exit 1'
run test-shell
expect "with a Mac's tools, a failing test in the top folder is found" stop "FAIL top_test.sh"
folder
mac_tools
script "$d/tool" $'#!/usr/bin/env bash\necho $1'
run lint
expect "with a Mac's tools, a script in the top folder is linted" stop "SC2086"
folder
mac_tools
run --eval 'jobs: ; @echo jobs=$(TEST_JOBS)' jobs
expect "with a Mac's tools, tests run one per core" pass "jobs=3"
folder
mac_tools
for t in bash sh make tr sed cat git; do ln -s "$(command -v "$t")" "$d/stub/$t"; done
code=0
out=$(cd "$d" && PATH="$d/stub" make -s setup 2>&1) || code=$?
expect "on a Mac, setup names the command that installs a missing tool" stop "brew install jq"

# What can't be read is an error, never one fewer to check. Root can read everything.
if [ "$(id -u)" -ne 0 ]; then
  folder
  script "$d/scripts/closed" $'#!/usr/bin/env bash\necho $1'
  chmod 000 "$d/scripts/closed"
  run lint
  expect "lint stops on a script it can't read, naming it" stop "can't read scripts/closed"
  folder
  script "$d/scripts/closed/tool" $'#!/usr/bin/env bash\necho $1'
  chmod 000 "$d/scripts/closed"
  run lint
  expect "lint stops on a folder it can't search, naming it" stop "scripts/closed"
  folder
  script "$d/scripts/closed/b_test.sh" $'#!/usr/bin/env bash\nexit 1'
  chmod 000 "$d/scripts/closed"
  run test-shell
  expect "test-shell stops on a folder it can't search, naming it" stop "scripts/closed"
else
  echo "skip the three cases of what can't be read: root can read everything"
fi

[ "$fails" -eq 0 ]
