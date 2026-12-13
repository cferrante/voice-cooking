#!/usr/bin/env bash
# The voice tools (AC 11 of step 002, decision 013): mise.toml pins the LiveKit server, the
# speech model files and the page's browser library; each download has a fixed version or
# revision and a SHA-256 in mise.lock; after make setup each is in place, a second setup needs
# no network, and mise refuses a file whose checksum doesn't match the lock.
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
server_pid=
trap '[ -z "$server_pid" ] || kill "$server_pid" 2>/dev/null; rm -rf "$work"' EXIT
fails=0

ok() { echo "ok   $1"; }
fail() {
  echo "FAIL $1"
  fails=$((fails + 1))
}

# Each tool and the file it must install.
tools=(
  "github:livekit/livekit|livekit-server"
  "http:whisper-base-en-model|model.bin"
  "http:whisper-base-en-config|config.json"
  "http:whisper-base-en-tokenizer|tokenizer.json"
  "http:whisper-base-en-vocabulary|vocabulary.txt"
  "http:piper-lessac-medium|en_US-lessac-medium.onnx"
  "http:piper-lessac-medium-config|en_US-lessac-medium.onnx.json"
  "http:livekit-client|livekit-client.umd.js"
)

# Pinned: every tool is in mise.toml, and each has a SHA-256 in mise.lock. An http tool's URL
# names a fixed revision (40 hex digits) or version (@x.y.z), never a branch that moves.
pins=$(python3 -I - "$repo/mise.toml" "$repo/mise.lock" <<'EOF'
import re, sys, tomllib

conf = tomllib.load(open(sys.argv[1], "rb")).get("tools", {})
lock = tomllib.load(open(sys.argv[2], "rb")).get("tools", {})
for name, spec in conf.items():
    url = spec.get("url", "") if isinstance(spec, dict) else ""
    entries = lock.get(name, [])
    checksum = entries[0].get("platforms.linux-x64", {}).get("checksum", "") if entries else ""
    fixed = "fixed" if re.search(r"/[0-9a-f]{40}/|@\d+\.\d+\.\d+/", url) else "moving"
    sha = "sha256" if checksum.startswith("sha256:") else "none"
    print(name, "http" if name.startswith("http:") else "other", fixed, sha)
EOF
)
for t in "${tools[@]}"; do
  name=${t%%|*}
  line=$(grep -E "^$name " <<<"$pins" || true)
  if [ -z "$line" ]; then
    fail "$name is pinned in mise.toml"
    continue
  fi
  read -r _ kind fixed sha <<<"$line"
  if [ "$sha" != sha256 ]; then
    fail "$name has a SHA-256 in mise.lock"
  elif [ "$kind" = http ] && [ "$fixed" != fixed ]; then
    fail "$name's URL names a fixed revision or version"
  else
    ok "$name is pinned with a SHA-256"
  fi
done

# In place after make setup: each file exists and isn't empty, and the server runs. Offline, so
# a tool that isn't installed yet fails here instead of downloading.
export MISE_OFFLINE=1
for t in "${tools[@]}"; do
  name=${t%%|*} file=${t##*|}
  dir=$(cd "$repo" && mise where "$name" 2>/dev/null) || dir=
  if [ -n "$dir" ] && [ -s "$dir/$file" ]; then
    ok "$name installs $file"
  else
    fail "$name installs $file (run make setup)"
  fi
done
# The binary is run by its path in mise's install, so another livekit-server on the PATH can't
# stand in for the pinned one.
want=$(sed -nE 's|^"github:livekit/livekit" = "([0-9.]+)"$|\1|p' "$repo/mise.toml")
bin=$(cd "$repo" && mise where github:livekit/livekit 2>/dev/null)/livekit-server || bin=
if [ -x "$bin" ] && out=$("$bin" --version 2>&1) && [ -n "$want" ] && grep -qF "$want" <<<"$out"; then
  ok "livekit-server $want runs"
else
  fail "livekit-server ${want:-?} runs: ${out:-no output}"
fi

# A second setup needs no network: with mise offline it still passes.
if out=$(make -s -C "$repo" setup 2>&1); then
  ok "a second make setup downloads nothing"
else
  fail "a second make setup downloads nothing"
  echo "$out" | tail -n 5
fi
unset MISE_OFFLINE

# A wrong checksum is refused. A file served on the loopback address stands in for a
# download; the same lock entry with the right checksum installs, so the refusal is the
# checksum's doing.
printf 'probe\n' >"$work/probe.txt"
python3 -I -c '
import functools, http.server, sys
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=sys.argv[1])
s = http.server.HTTPServer(("127.0.0.1", 0), h)
open(sys.argv[2], "w").write(str(s.server_port))
s.serve_forever()' "$work" "$work/port" 2>/dev/null &
server_pid=$!
for _ in $(seq 50); do [ -s "$work/port" ] && break; sleep 0.1; done
port=$(cat "$work/port" 2>/dev/null || true)
right=$(sha256sum "$work/probe.txt" | cut -d' ' -f1)
probe() { # probe <case> <checksum>
  local d="$work/$1"
  mkdir -p "$d"
  printf '[tools]\n"http:probe" = { version = "1", url = "http://127.0.0.1:%s/probe.txt" }\n' "$port" >"$d/mise.toml"
  printf 'lockfile_version = 5\n\n[[tools."http:probe"]]\nversion = "1"\nbackend = "http:probe"\nspecifiers = ["1"]\n\n[tools."http:probe"."platforms.linux-x64"]\nchecksum = "sha256:%s"\nurl = "http://127.0.0.1:%s/probe.txt"\n' "$2" "$port" >"$d/mise.lock"
  (cd "$d" && MISE_TRUSTED_CONFIG_PATHS="$d" MISE_DATA_DIR="$d/data" MISE_CACHE_DIR="$d/cache" \
    mise install --locked http:probe 2>&1)
}
if [ -z "$port" ]; then
  fail "the loopback file server started"
else
  if out=$(probe right "$right"); then ok "the right checksum installs"; else
    fail "the right checksum installs"
    echo "$out" | tail -n 3
  fi
  wrong=$(printf '%064d' 0)
  if out=$(probe wrong "$wrong"); then
    fail "a wrong checksum is refused: it installed"
  elif grep -qi checksum <<<"$out"; then
    ok "a wrong checksum is refused"
  else
    fail "a wrong checksum is refused: it failed, but not on the checksum"
    echo "$out" | tail -n 3
  fi
fi

[ "$fails" -eq 0 ]
