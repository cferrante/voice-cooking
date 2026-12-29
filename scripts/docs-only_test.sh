#!/usr/bin/env bash
# Whether a change holds only documents, so that the Mac check can be left out (decision 041).
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fails=0

g() { git -C "$work" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false -c core.hooksPath=/dev/null "$@"; }

# says <true|false|an error> <what> <command that changes files>...
says() {
  local want=$1 what=$2 got
  shift 2
  g checkout -q -B change base
  (cd "$work" && "$@")
  g add -A
  g commit -q --allow-empty -m change
  got=$(cd "$work" && "$repo/scripts/docs-only" base) || got="an error"
  if [ "$got" = "$want" ]; then echo "ok   $what: $want"; else
    echo "FAIL $what: $got, not $want"
    fails=$((fails + 1))
  fi
}
write() { for f in "$@"; do mkdir -p "$(dirname "$f")" && echo changed >>"$f"; done; }

g init -q -b base
(cd "$work" && write README.md docs/using.md docs/images/page.png cook voice/web.py .github/workflows/mac.yml notes.txt)
g add -A
g commit -q -m base

says true "a page" write README.md
says true "pages and a picture, one of them new" write docs/using.md docs/new/page.md docs/images/page.png
says true "a page taken away" rm docs/using.md
says true "a page with a space in its name" write "docs/a page.md"
says true "a page with an accent in its name" write "docs/purée.md"
says false "code" write voice/web.py
says false "code after a page" write README.md voice/web.py
says false "code before a page" write cook docs/using.md
says false "a file with no ending" write cook
says false "the check itself" write .github/workflows/mac.yml
says false "code taken away" rm voice/web.py
says false "code renamed as a page" mv voice/web.py voice/web.md
says false "a name that only holds .md" write voice/x.md.py
says false "a picture outside docs/images" write voice/page.png
says false "nothing" true

# What `base` gained since the branch left it isn't this change's.
g checkout -q -B change base
(cd "$work" && write README.md)
g commit -qam page
g checkout -q base
(cd "$work" && write cook)
g commit -qam "code on base"
g checkout -q change
got=$(cd "$work" && "$repo/scripts/docs-only" base) || got="an error"
if [ "$got" = true ]; then echo "ok   code added to the base since: true"; else
  echo "FAIL code added to the base since: $got, not true"
  fails=$((fails + 1))
fi

if (cd "$work" && "$repo/scripts/docs-only" nowhere) >/dev/null 2>&1; then
  echo "FAIL a base that doesn't exist is an error"
  fails=$((fails + 1))
else echo "ok   a base that doesn't exist is an error"; fi

[ "$fails" -eq 0 ]
