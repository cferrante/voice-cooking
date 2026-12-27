#!/usr/bin/env bash
# The Mac check (step 007, AC 13; decision 034): it runs on every pull request, can't be skipped or
# pass with a failed step, and does what a new person does, then what a developer does.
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
job = next(iter(jobs.values()), {})
steps = job.get("steps", [])
commands = [line.strip() for step in steps for line in step.get("run", "").splitlines()]
fails = 0


def check(what: str, passed: bool) -> None:
    global fails
    print(f"{'ok  ' if passed else 'FAIL'} {what}")
    fails += not passed


def place(command: str) -> int:
    """Where the first line that runs this command is, or -1."""
    found = rf"(^|\s){re.escape(command)}(\s|$|\))"
    return next((i for i, line in enumerate(commands) if re.search(found, line)), -1)


# YAML 1.1 reads the key `on` as true. With no value, pull_request has no branch or path filter.
check("it runs on every pull request and on nothing else", flow.get(True) == {"pull_request": None})
check("it is one job, on an Apple-chip Mac", len(jobs) == 1 and job.get("runs-on") == "macos-26")
check(
    "no step can be skipped, or fail unseen",
    bool(steps) and not any(key in part for part in (job, *steps) for key in ("if", "continue-on-error")),
)
check("it stops after 15 minutes", 0 < job.get("timeout-minutes", 0) <= 15)
check("it can only read the repo", flow.get("permissions") == {"contents": "read"} and "permissions" not in job)
order = [
    "./cook --yes",
    "voice status",
    "./cook stop",
    "brew install make bash jq",
    "make setup",
    "make verify",
]
places = [place(command) for command in order]
check(f"it runs, in order: {', '.join(order)}", -1 not in places and places == sorted(places))
new_person = [line for line in commands[: place("brew install make bash jq")] if "./cook" in line]
check(
    "./cook runs with only what macOS has",
    bool(new_person) and all("PATH=/usr/bin:/bin:/usr/sbin:/sbin" in line for line in new_person),
)
pinned = re.search(r"MISE_VERSION:-([\d.]+)", installer)
mise = [step["with"]["version"] for step in steps if step.get("uses", "").startswith("jdx/mise-action@")]
check("its mise is the version bin/mise fixes", pinned is not None and mise == [pinned[1]])
sys.exit(fails > 0)
EOF
