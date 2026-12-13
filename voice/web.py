"""The agent's page and WebSocket on one port (decision 018): the only module that imports FastAPI
and uvicorn (decision 017).

Only the agent's own page may open the WebSocket (AC 10): a browser lets any website open a
WebSocket to localhost, so a connection with any other origin, or none, is refused with 403
before it is accepted.
"""

from pathlib import Path

import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse, PlainTextResponse

from voice import pipeline
from voice.control import HOST

PAGE_DIR = Path(__file__).resolve().parent / "page"


def allowed_origins(port: int) -> set[str]:
    return {f"http://localhost:{port}", f"http://127.0.0.1:{port}"}


def make_app(port: int) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    origins = allowed_origins(port)

    @app.get("/")
    async def page() -> FileResponse:
        return FileResponse(PAGE_DIR / "index.html", media_type="text/html")

    @app.get("/capture.js")
    async def capture() -> FileResponse:
        return FileResponse(PAGE_DIR / "capture.js", media_type="text/javascript")

    @app.get("/health")
    async def health() -> PlainTextResponse:
        return PlainTextResponse("ok")

    @app.websocket("/ws")
    async def audio(websocket: WebSocket) -> None:
        if websocket.headers.get("origin") not in origins:
            await websocket.close()  # closed before accepting: the client gets HTTP 403
            return
        await websocket.accept()
        await pipeline.run_echo(websocket, sorted(origins))  # the echo spike (row 002.4)

    return app


def serve(port: int) -> None:
    # A message is at most one second of audio (voice.wire); uvicorn refuses anything far larger.
    uvicorn.run(make_app(port), host=HOST, port=port, log_level="info", ws_max_size=64 * 1024)
