# Decisions

The parts of the system, the ten decisions that shape it most, and every decision record.
Each choice between real options has its own record in [decisions/](decisions/), written from
[the template](decisions/000-template.md) with the spec of the step that needs it.

## Architecture

```mermaid
%% One box per part, top to bottom; parts outside the system are dashed. Update this diagram
%% in the same commit as a decision that adds a part or changes how data flows.
flowchart TB
  cook([Home cook]) -->|typed command| session[Cooking session]
  session -->|reply| cook
  session -->|one line per turn| log[(Turn log)]
  mealie[/Mealie, from the second milestone/]:::outside -.->|recipe, through its API| session
  classDef outside stroke-dasharray: 5 5
```

A home cook types a command; the cooking session matches it, moves through the recipe,
replies, and appends the turn to the turn log. The first milestone uses one recipe built into
the program; Mealie supplies recipes from the second. Voice joins in step 002.

## Top ten

The decisions a new reader most needs, most important first. Each links its record.

| # | Decision | Why | Cost | Record |
|---|---|---|---|---|
| 1 | Build on Mealie, as a separate add-on that uses its API | Real recipes cooks already keep, with no change to Mealie | None; a Mealie instance from the second milestone | [001](decisions/001-build-on-mealie.md) |
| 2 | Commands matched by fixed rules, with no language model | No made-up answers; one step per command; testable and free | Words outside the table get "I can't do that yet." | [005](decisions/005-commands-matched-by-rules.md) |
| 3 | Python for the cooking session core | Runs in the voice agent's process; no second service | None; Python tooling in the checks | [003](decisions/003-python-session-core.md) |
| 4 | A session core with no input or output | Text and voice use the same core; deterministic tests | Edges pass time and streams in | [006](decisions/006-session-core-without-io.md) |
| 5 | Mealie's conventions, each adopted when a step needs it | Work moves to Mealie unchanged, with no tooling ahead of features | None; each step's setup time | [002](decisions/002-mealie-conventions-when-needed.md) |
| 6 | Python tooling as Mealie runs it: uv, ruff, mypy and pytest | Same tools, versions and settings as Mealie, in one lock | None; about 44 MB of downloads | [004](decisions/004-python-tooling-like-mealie.md) |
| 7 | One recipe built into the program for the first milestone | Voice first, with nothing to run | A recipe loader in the second milestone | [007](decisions/007-one-recipe-built-in.md) |
| 8 | The turn log as JSON Lines in one file | The log is the test data; append-only, no service | A few hundred bytes a turn | [008](decisions/008-turn-log-json-lines.md) |

## Appendix: every decision

Every record in number order, including those superseded.

| # | Decision | Status | Record |
|---|---|---|---|
| 001 | Build on Mealie, as a separate add-on that uses its API | Accepted | [001](decisions/001-build-on-mealie.md) |
| 002 | Mealie's conventions, each adopted when a step needs it | Accepted | [002](decisions/002-mealie-conventions-when-needed.md) |
| 003 | Python for the cooking session core | Accepted | [003](decisions/003-python-session-core.md) |
| 004 | Python tooling as Mealie runs it: uv, ruff, mypy and pytest | Accepted | [004](decisions/004-python-tooling-like-mealie.md) |
| 005 | Commands matched by fixed rules, with no language model | Accepted | [005](decisions/005-commands-matched-by-rules.md) |
| 006 | A session core with no input or output | Accepted | [006](decisions/006-session-core-without-io.md) |
| 007 | One recipe built into the program for the first milestone | Accepted | [007](decisions/007-one-recipe-built-in.md) |
| 008 | The turn log as JSON Lines in one file | Accepted | [008](decisions/008-turn-log-json-lines.md) |
