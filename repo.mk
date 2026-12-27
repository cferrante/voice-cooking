# This repo's own checks, added to verify-fast (see the Makefile).

# The one command that installs and starts the assistant (decision 032).
REPO_SHELL_FILES += cook

# The Python check (decision 004): ruff format and lint, mypy, then pytest, through the
# py:check mise task, in the locked environment. It runs once the repo holds Python code.
# No bytecode is written: a cached copy is trusted by source size and mtime to the second, so
# a file broken and put back within a second could run stale code.
REPO_CHECKS += py-check
.PHONY: py-check
py-check:
	@if [ -z "$$(find . -name '*.py' -not -path './.venv/*' -not -path './.git/*' -print -quit)" ]; then \
	  echo "py-check: no Python code yet"; \
	else PYTHONDONTWRITEBYTECODE=1 mise run --quiet py:check; fi

# The tests that load a speech model (decision 015): in make verify, before each pull request
# and in CI, not in verify-fast. A prerequisite added here runs after verify-fast's.
verify: py-model-check
.PHONY: py-model-check
py-model-check:
	@PYTHONDONTWRITEBYTECODE=1 mise run --quiet py:test-models

# A security audit of the workflow files (decision 020), offline, so it needs no token: beside
# the workflow lint in make verify.
WORKFLOW_DIR ?= .github/workflows
verify: workflow-audit
.PHONY: workflow-audit
workflow-audit:
	@zizmor --offline --quiet $(WORKFLOW_DIR)

# make setup also installs the agent's Python packages from uv.lock (AC 11 of step 002), so the
# agent's first start downloads nothing. A prerequisite runs before setup's own recipe, so this
# installs the pinned Python and uv first; mise which names their files without installing more.
setup: py-sync
.PHONY: py-sync
py-sync:
	@mise install --locked python uv
	@UV_PYTHON_DOWNLOADS=never "$$(mise which uv)" sync --locked --python "$$(mise which python)"
