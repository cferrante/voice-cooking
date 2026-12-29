#!/usr/bin/env bash
# The Mac check (step 007, AC 13; decisions 034 and 041): it runs on every pull request that changes more
# than documents, can't pass with a failed step, and does what a new person does, then what a developer does.
# Usage: mac-check_test.sh [workflow file]
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
cd "$repo"
export UV_PYTHON_DOWNLOADS=never

uv run --locked python -B - "${1:-.github/workflows/mac.yml}" bin/mise <<'EOF'
import re
import sys
from pathlib import Path

import yaml

page, installer = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
flow = yaml.safe_load(page.read_text()) if page.exists() else {}
jobs = flow.get("jobs", {})
job, changes = jobs.get("mac", {}), jobs.get("changes", {})
steps = job.get("steps", [])
commands = [line.strip() for step in steps for line in step.get("run", "").splitlines()]
fails = 0


def check(what: str, passed: bool) -> None:
    global fails
    print(f"{'ok  ' if passed else 'FAIL'} {what}")
    fails += not passed


def place(command: str) -> int:
    """Where the line that is exactly this command is, or -1: nothing around it can hide its failure."""
    return commands.index(command) if command in commands else -1


# YAML 1.1 reads the key `on` as true. With no value, pull_request has no branch or path filter.
check("it runs on every pull request and on nothing else", flow.get(True) == {"pull_request": None})
check("one job is on an Apple-chip Mac", len(jobs) == 2 and job.get("runs-on") == "macos-26")
asks = changes.get("steps", [{}])[-1]
check(
    "the other one asks what changed, on Linux",
    str(changes.get("runs-on")).startswith("ubuntu-")
    and changes.get("outputs") == {"docs_only": "${{ steps.changed.outputs.docs_only }}"}
    and asks.get("id") == "changed"
    and asks.get("env") == {"BASE": "${{ github.event.pull_request.base.sha }}"}
    and asks.get("run", "").splitlines() == ['docs_only=$(./scripts/docs-only "$BASE")', 'echo "docs_only=$docs_only" >>"$GITHUB_OUTPUT"'],
)
# With no `!cancelled()`, GitHub would skip the Mac when the first job fails, and call that a pass.
check(
    "the Mac is left out only when that says documents only, never because it failed",
    job.get("needs") == "changes"
    and job.get("if") == "${{ !cancelled() && needs.changes.outputs.docs_only != 'true' }}",
)
check(
    "no step can be skipped, or fail unseen",
    bool(steps) and not any(key in part for part in steps for key in ("if", "continue-on-error", "shell"))
    and "continue-on-error" not in job
    and not any("||" in line or line.startswith("set +e") for line in commands),
)
check("it stops after 15 minutes", 0 < job.get("timeout-minutes", 0) <= 15)
check("it can only read the repo", flow.get("permissions") == {"contents": "read"} and not any("permissions" in part for part in jobs.values()))
macos_only = "PATH=/usr/bin:/bin:/usr/sbin:/sbin"
order = [
    f"{macos_only} ./cook --yes",
    f"{macos_only} ./cook",
    "out=$(.venv/bin/python -B -m voice status)",
    f"out=$({macos_only} ./cook stop)",
    "brew install make bash jq",
    "make setup",
    "make verify",
]
places = [place(command) for command in order]
check(f"it runs, in order, each by itself: {'; '.join(order)}", -1 not in places and places == sorted(places))
pinned = re.search(r"MISE_VERSION:-([\d.]+)", installer)
mise = [step["with"]["version"] for step in steps if step.get("uses", "").startswith("jdx/mise-action@")]
check("its mise is the version bin/mise fixes", pinned is not None and mise == [pinned[1]])
sys.exit(fails > 0)
EOF
