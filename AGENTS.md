# Repository guide

A hands-free voice cooking assistant that guides a cook through a Mealie recipe, answering only from the recipe.

How work is done here: [CONTRIBUTING.md](CONTRIBUTING.md).

## Commands

- `make setup`: once per clone; needs mise. Installs the tools `mise.toml` pins, from
  `mise.lock` (a tool change: edit `mise.toml`, run `mise lock --platform linux-x64`,
  commit both).
- `make verify-fast`: lint and the repo's own shell tests, `TEST_JOBS` at once (default one
  per core). Run it before each commit; it must pass.
- `make verify`: adds the full-history secret scan and workflow lint. CI runs it; run it
  before a pull request.
- This repo's own targets go in `repo.mk` (`REPO_CHECKS += <target>` adds one to
  `verify-fast`, `REPO_SHELL_FILES += <path>` lints another script); the `Makefile` holds
  only the common targets and isn't edited.

## Where things are

- `docs/roadmap.md`: milestones, every step and its status, and at most two next steps.
- `docs/steps/`: a folder per step: its spec, approved before any code, and its
  plan with checks, deviations and review outcomes.
- `docs/decisions/`: one record per decision, never renumbered.

## Invariants

<!-- Rules that must hold in this system that no hook enforces, each with the test that
     proves it. Delete this comment when the first one is added. -->

## Gotchas

<!-- What surprised someone once, and what to do about it. -->
