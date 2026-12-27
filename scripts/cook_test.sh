#!/usr/bin/env bash
# ./cook and bin/mise (step 007, decisions 032 and 033). bin/mise is the script mise writes to
# install itself: it fixes one version, the one CI uses, and refuses a download that isn't the
# expected one. Nothing here downloads: a stand-in takes the place of curl and of wget.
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
check() { # check <what> <command...>
  local what=$1
  shift
  if "$@"; then ok "$what"; else fail "$what"; fi
}

# One version of mise, for the person running ./cook and for CI.
version=$(sed -nE 's/.*mise_version="\$\{MISE_VERSION:-([0-9.]+)\}".*/\1/p' "$repo/bin/mise" 2>/dev/null || true)
ci=$(sed -nE 's/^ *version: *([0-9]{4}\.[0-9.]+) *$/\1/p' "$repo/.github/workflows/ci.yml")
check "bin/mise can be run" test -x "$repo/bin/mise"
check "bin/mise fixes the version CI uses (${version:-none}, CI ${ci:-none})" test -n "$version" -a "$version" = "$ci"

# A checksum for each archive the two systems may get.
for system in linux-x64 macos-arm64; do
  for ext in tar.gz tar.zst; do
    check "bin/mise holds a checksum for $system ($ext)" \
      grep -qE "\"[0-9a-f]{64}  \./mise-v${version:-none}-$system\.$ext\"" "$repo/bin/mise"
  done
done

# A download that isn't the expected file is refused, and nothing is installed.
mkdir -p "$work/bin" "$work/system"
# Every program of the system but the two that download, so that wget is tried without curl.
ln -s /bin/* /usr/bin/* "$work/system/" 2>/dev/null || true
rm -f "$work/system/curl" "$work/system/wget"
cat >"$work/bin/curl" <<'EOF'
#!/usr/bin/env bash
# Stands in for a download that was changed: writes something else to the file asked for.
while [ $# -gt 0 ]; do
  case $1 in -*[oO]) out=$2 ;; esac
  shift
done
echo "$out" >>"$DOWNLOAD_LOG"
echo "not mise" >"$out"
EOF
chmod +x "$work/bin/curl"
for program in curl wget; do
  mkdir "$work/$program" "$work/$program/home"
  cp "$work/bin/curl" "$work/$program/$program"
  rc=0
  env -i HOME="$work/$program/home" PATH="$work/$program:$work/system" DOWNLOAD_LOG="$work/$program.log" \
    "$repo/bin/mise" --version >"$work/out" 2>&1 || rc=$?
  installed=$(find "$work/$program/home" -type f)
  if [ -s "$work/$program.log" ] && [ "$rc" -ne 0 ] && grep -q "checksum mismatch" "$work/out" && [ -z "$installed" ]; then
    ok "a changed download of mise is refused, with only $program"
  else
    fail "a changed download of mise is refused, with only $program (exit $rc, installed: ${installed:-nothing})"
    tail -n 3 "$work/out"
  fi
done

[ "$fails" -eq 0 ]
