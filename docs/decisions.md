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
| 2 | Python for the cooking session core | Runs in the voice agent's process; no second service | None; Python tooling in the checks | [003](decisions/003-python-session-core.md) |
| 3 | Mealie's conventions, each adopted when a step needs it | Work moves to Mealie unchanged, with no tooling ahead of features | None; each step's setup time | [002](decisions/002-mealie-conventions-when-needed.md) |

## Appendix: every decision

Every record in number order, including those superseded.

| # | Decision | Status | Record |
|---|---|---|---|
| 001 | Build on Mealie, as a separate add-on that uses its API | Accepted | [001](decisions/001-build-on-mealie.md) |
| 002 | Mealie's conventions, each adopted when a step needs it | Accepted | [002](decisions/002-mealie-conventions-when-needed.md) |
| 003 | Python for the cooking session core | Accepted | [003](decisions/003-python-session-core.md) |
