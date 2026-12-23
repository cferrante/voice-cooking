# 011. A fresh LiveKit key pair per start, held only in the environment

Date: 2026-12-13

## Status

Superseded by 016

Replaced by [decision 016](016-pipecat-over-websocket.md): with one process on the loopback address there
is no LiveKit key pair to hold.

## Decision

The start command generates a random LiveKit API key and secret each time and passes them
only through the environment to the server, the agent and the page's token endpoint; the page
receives a join token for one room that expires within 15 minutes.

## Why

| Driver | What it means for this decision |
|---|---|
| Secrets stay off disk and out of output | A pair that lives only as long as the processes needs no store and can't leak from one |
| The hosted path changes only the source | LiveKit Agents reads `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` from the environment; a hosted run fills them from a secret manager, with no code change |
| The browser never holds the secret | A leaked join token opens one room for minutes |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Restarts | Open pages lose their room and rejoin with a new token |

## Options rejected

| Option | Why it lost |
|---|---|
| The server's built-in development key | Published in its documentation, so it is no secret, and code written against it carries a fixed key forward |
| A key file outside the repo, mode 600 | Still a secret on disk |

## Revisit when

- The system runs on more than one machine: then a long-lived pair from a secret manager,
  with rotation.
