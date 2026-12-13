"""The agent's page and WebSocket on one port (decision 018): the only module that imports FastAPI
and uvicorn (decision 017).

Only the agent's own page may open the WebSocket (AC 10): a browser lets any website open a
WebSocket to localhost, so a connection with any other origin, or none, is refused with 403
before it is accepted.
"""

from pathlib import Path

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, PlainTextResponse

from voice.control import HOST

PAGE = Path(__file__).resolve().parent / "page" / "index.html"


def allowed_origins(port: int) -> set[str]:
    return {f"http://localhost:{port}", f"http://127.0.0.1:{port}"}


def make_app(port: int) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    origins = allowed_origins(port)

    @app.get("/")
    async def page() -> FileResponse:
        return FileResponse(PAGE, media_type="text/html")

    @app.get("/health")
    async def health() -> PlainTextResponse:
        return PlainTextResponse("ok")

    @app.websocket("/ws")
    async def audio(websocket: WebSocket) -> None:
        if websocket.headers.get("origin") not in origins:
            await websocket.close()  # closed before accepting: the client gets HTTP 403
            return
        await websocket.accept()
        try:
            while True:  # the audio path arrives in row 002.4
                await websocket.receive()
        except WebSocketDisconnect, RuntimeError:
            return

    return app


def serve(port: int) -> None:
    uvicorn.run(make_app(port), host=HOST, port=port, log_level="info")
