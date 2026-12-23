# 007. One recipe built into the program for the first milestone

Date: 2026-12-12

## Status

Accepted

## Decision

The first milestone uses one short recipe written into the program (soft scrambled eggs: six
ingredients, six steps); recipes come from Mealie from the second milestone.

## Why

| Driver | What it means for this decision |
|---|---|
| Voice first | The first milestone proves a cook can follow a recipe by voice; where the recipe comes from doesn't change that |
| Nothing to run | No Mealie instance, token or API format is needed before the voice loop works |
| Known content | Tests can name exact lines ("2 tablespoons butter") |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Later work | A recipe loader and Mealie's format arrive in the second milestone; the core already takes any `Recipe` |

## Options rejected

| Option | Why it lost |
|---|---|
| Recipes from Mealie from the start | A service, a secret and an API format before anything a cook can try |
| A recipe file loaded at start | A file format with no second recipe to use it yet |

## Revisit when

- The first milestone is Done.
