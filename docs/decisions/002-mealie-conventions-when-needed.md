# 002. Mealie's conventions, each adopted when a step needs it

Date: 2026-12-12

## Status

Accepted

## Decision

This repo follows the Mealie project's conventions, adopting each one only in the step its
trigger names, and nothing on the list arrives before its trigger.

| Convention | Adopted when |
|---|---|
| Conventional Commits with Mealie's types, including `dev` | Now: already in [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| uv with `uv.lock`, ruff, mypy and pytest, run as mise tasks | The first Python code |
| Pull request template with Mealie's sections, including "AI / LLM assistance" | The first pull request with code: step 001 |
| ASD-STE100 Simplified Technical English for agent-written commits and pull requests, and the CI check on pull request titles | When more than one person opens or reviews pull requests regularly |
| GitHub Flow from Mealie's `mealie-next` branch, and the AGPL-3.0 licence | When the assistant is proposed to Mealie or uses Mealie's code |

Updated 2026-12-12: the pull request template moved from "the first pull request a second
person reviews" to step 001, so every pull request with code reads the same from the start.

Updated 2026-12-23: changed in part by [027](027-mealies-writing-style-now.md), which adopts the writing
style now. The CI check on pull request titles keeps its trigger.

Updated 2026-12-23: what a pull request to Mealie must meet, read that day in its
`pull-request-lint.yml` and pull request template. It uses Mealie's own template, whose required headings
are checked word for word. Its title starts with `feat`, `fix`, `docs`, `chore` or `dev`, and has no scope
apart from `deps`, `auto`, `l10n` or `config`. This repo's types `test`, `refactor` and `ci` aren't accepted there.

## Why

| Driver | What it means for this decision |
|---|---|
| The assistant may be offered to Mealie ([decision 001](001-build-on-mealie.md)) | Code, commits and pull requests written to Mealie's conventions move there without being rewritten |
| Tooling ahead of features slows delivery | Each convention costs setup and upkeep, and pays off only when something uses it: a linter needs code, a template needs someone reading pull requests |
| A trigger is an observable event | A branch review can check that a convention arrived in the step that met its trigger, and in no earlier one |

Source: Mealie's `mealie-next` branch, read 2026-12-12: `mise.toml`, `uv.lock`,
`.github/pull_request_template.md`, `.github/workflows/pull-request-lint.yml`,
`.github/semantic.yml`, `CONTRIBUTING.md` ("Writing Style") and `LICENSE`. The repo changes
often; each step rechecks the files it adopts.

## Cost

| Item | Cost |
|---|---|
| Money | None: every tool on the list is free and open source |
| Time | Each convention's setup, paid and measured in the step that adopts it |
| Drift | Mealie may change a convention before its trigger; the adopting step uses the version current then |

## Options rejected

| Option | Why it lost |
|---|---|
| Adopt every convention now | Tooling and process before any feature, and checks with nothing to check |
| Ignore Mealie's conventions | Offering the assistant later would mean rewriting history, the licence and the tooling |

## Revisit when

- The assistant is no longer meant to be offered to Mealie.
- Mealie drops or replaces a convention on the list.
- A convention is needed before its trigger.
