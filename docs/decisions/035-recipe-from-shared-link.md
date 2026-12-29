# 035. A recipe comes from a link that the cook shares in Mealie

Date: 2026-12-28

## Status

Accepted

## Context

The assistant needs one recipe from a cook's Mealie, where recipes are private unless the cook changes that. A new person
should be able to connect the two in a few minutes.

## Decision

The cook shares a recipe in Mealie and gives the link to the start command: `./cook "<link>"`; the assistant has no Mealie
login, token or address setting.

## Why

| Driver | What it means for this decision |
|---|---|
| Nothing to set up | There is no token to make, store or type a passphrase for |
| Little harm if it leaks | The link opens one recipe, to read, for a limited time. Asking for the list of recipes without a login was refused |
| No wrong recipe | The link is the recipe, so there is no name to match and no choice between two that share one |
| Recipes stay private | A link to a private recipe opened without a login, and gave the same reply as a token did |

Tried on Mealie v3.32.0, 2026-12-28, with one recipe. Mealie's reply took 0.13 s.

## Cost

| Item | Cost |
|---|---|
| Money | None |
| The cook's effort | A link is made in Mealie for each recipe, and pasted in a terminal |
| Links expire | After 30 days, unless the cook chooses another date. A new link is then needed |
| One message for two faults | From Mealie's code, an expired link gets the same answer as one that never existed, so the assistant can say only that it is one of the two |
| Where the link works | One that starts with `http://localhost` opens only on the computer that runs Mealie |
| No list of recipes | The assistant sees only the recipe it was given |

## Options rejected

| Option | Why it lost |
|---|---|
| A Mealie token, and the recipe's name | A token has to be made and kept safe, and it can also change recipes: no read-only kind was found. It is what a list of recipes on the page would need |
| Mealie's email and password | They give full access to the account |
| Recipes marked public | The cook would have to open their recipes to anyone who can reach their Mealie |
| A file exported from Mealie | A file to find and pass on for each recipe, which is more work than a link |

## Revisit when

- The step that lets a cook choose from their recipes on the page starts. A list needs a login, so the token comes back then,
  or the cook pastes a link on the page.
- Mealie offers a read-only token.
