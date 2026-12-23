# 001. Build on Mealie, as a separate add-on that uses its API

Date: 2026-12-12

## Status

Accepted

## Decision

Recipes come from Mealie, the self-hosted recipe manager, read through its REST API by an
assistant that runs as a separate add-on and changes nothing in Mealie itself.

## Why

| Driver | What it means for this decision |
|---|---|
| Real recipe data | Cooks who already keep their recipes in Mealie can cook any of them, instead of a set written for this assistant |
| An API meant for other programs | Mealie's README: "Mealie also provides an API for interactions from 3rd party applications." Each instance serves its own API reference at `/docs` |
| No change to Mealie needed | Mealie describes no plugin system; its integrations use the API, webhooks and event subscriptions. A separate add-on waits on no one's approval |
| A route to contributing | If Mealie's maintainers want it, the assistant can be offered to the project ([decision 002](002-mealie-conventions-when-needed.md) prepares for that) |

Sources, read 2026-12-12: Mealie's README on its `mealie-next` branch, its documentation's
"API Usage" page, and its GitHub page (latest release v3.33.0).

## Cost

| Item | Cost |
|---|---|
| Money | None: Mealie is free and open source (AGPL-3.0) |
| Running it | A Mealie instance, from the second milestone on; how it runs is chosen then |
| Secrets | Mealie's API uses long-lived tokens made on its `/user/profile/api-tokens` page; the token is read from a secret store at run time, never written to disk |
| Coupling | Mealie's recipe format and API can change; the add-on pins the version it is tested against |

The first milestone uses one recipe built into the program and needs no Mealie instance.

## Options rejected

| Option | Why it lost |
|---|---|
| Tandoor Recipes | Also self-hosted and AGPL-3.0, with a selling exception added (its README, read 2026-12-12). The assistant is meant for Mealie's cooks and possibly Mealie's project, so a second recipe manager would add a second API to support with no cook asking for it |
| Recipe web pages, read directly | Every site's markup differs, and there is no store of a cook's own recipes; Mealie already imports pages, so its API gives the same recipes in one format |
| Recipes built into the assistant only | No real data; kept only for the first milestone |
| A change inside Mealie | Waits on its maintainers; possible later, if they agree |

## Revisit when

- Mealie's API stops serving what a cooking session needs: a recipe's steps and ingredients.
- Mealie's maintainers ask for the assistant inside Mealie rather than beside it.
