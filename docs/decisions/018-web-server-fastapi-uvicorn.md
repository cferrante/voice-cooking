# 018. The agent's web server: FastAPI and uvicorn, at Mealie's versions

Date: 2026-12-13

## Status

Accepted

## Decision

The agent serves its page and its WebSocket on one port with FastAPI under uvicorn, pinned to
the versions Mealie pins (`fastapi` 0.165.2, `uvicorn` 0.56.0), and hands each WebSocket to
Pipecat's FastAPI transport; FastAPI and uvicorn are imported only by the agent's web module
([decision 017](017-voice-parts-behind-own-interfaces.md)).

## Why

| Driver | What it means for this decision |
|---|---|
| One port for the page and the WebSocket | The step's spec allows one; Pipecat's own WebSocket server can't serve a page beside it |
| A transport Pipecat maintains | Pipecat ships a FastAPI WebSocket transport (`pipecat-ai[websocket]`), so this repo writes no transport of its own |
| The same stack as Mealie | Mealie's server is FastAPI under uvicorn, pinned at these versions (`mealie-next` `pyproject.toml`, read 2026-12-13), so the web side reads the same to its maintainers ([decision 002](002-mealie-conventions-when-needed.md)) |
| Room to grow | The second milestone's screen, kept in step with the voice, is more routes and messages in the same process |

## Cost

| Item | Cost |
|---|---|
| Money | None |
| Download | 0.4 MB, five packages: `fastapi` (MIT), `starlette` (BSD-3-Clause), `uvicorn` (BSD-3-Clause), `opentelemetry-api` (Apache-2.0), `annotated-doc` (MIT) (PyPI, read 2026-12-13) |
| Upgrades | FastAPI is below 1.0 and releases often (168 releases since 0.115.0); the lock holds it, and it moves when Mealie's does |
| Own code | The origin check: FastAPI doesn't check a WebSocket's origin, so the web module refuses any but its own page's, tested on every commit |

## Options rejected

| Option | Why it lost |
|---|---|
| Pipecat's own WebSocket server, with the page on a second port from the standard library | Two listeners to start, stop and secure, and a spec change; the second milestone's screen would bring a web framework anyway |
| `aiohttp`, already installed with Pipecat | One port, but a Pipecat transport of this repo's own to write and keep working through each Pipecat release |

## Revisit when

- Mealie moves to another web framework.
- Pipecat drops its FastAPI transport.
