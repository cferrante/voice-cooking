# This repo's own checks, added to verify-fast (see the Makefile).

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
