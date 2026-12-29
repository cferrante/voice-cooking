"""The agent's page and WebSocket on one port (decision 018): the only module that imports FastAPI
and uvicorn (decision 017).

The speech parts are loaded on the first connection and kept, so start, stop and status load
no model; each page then gets its own conversation, logging its turns to the turn log.

Only the agent's own page may open the WebSocket (AC 10): a browser lets any website open a
WebSocket to localhost, so a connection with any other origin, or none, is refused with 403
before it is accepted.
"""

import asyncio
import os
from collections.abc import Callable
from pathlib import Path

import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse, PlainTextResponse
from loguru import logger

from cooking.__main__ import log_path
from cooking.recipe import SCRAMBLED_EGGS, Recipe
from cooking.turnlog import Turn
from voice import pipeline
from voice.control import HOST
from voice.conversation import Conversation
from voice.interfaces import Synthesizer, Transcriber
from voice.models import ModelMissing

Speech = tuple[Transcriber, Synthesizer]

PAGE_DIR = Path(__file__).resolve().parent / "page"


def allowed_origins(port: int) -> set[str]:
    return {f"http://localhost:{port}", f"http://127.0.0.1:{port}"}


def local_speech() -> Speech:
    """Whisper and Piper, from the pins make setup installed."""
    from voice.stt_whisper import WhisperTranscriber
    from voice.tts_piper import PiperSynthesizer

    return WhisperTranscriber.installed(), PiperSynthesizer.installed()


def turn_writer(path: Path) -> Callable[[Turn], None]:
    """Appends each turn to the log; a failed write is reported in the agent's log, and the cook
    still hears the reply."""

    def write(turn: Turn) -> None:
        try:
            with path.open("a", encoding="utf-8", errors="surrogateescape") as log:
                log.write(turn.line())
        except OSError as e:
            logger.error(f"can't write the turn log {path}: {e.strerror}")

    return write


def make_app(port: int, speech: Callable[[], Speech], turn_log: Path, recipe: Recipe = SCRAMBLED_EGGS) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    origins = allowed_origins(port)
    write_turn = turn_writer(turn_log)
    loaded: list[Speech] = []
    loading = asyncio.Lock()

    async def speech_parts() -> Speech:
        async with loading:
            if not loaded:
                loaded.append(await asyncio.to_thread(speech))
        return loaded[0]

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
        try:
            transcriber, synthesizer = await speech_parts()
        except Exception as e:  # the page is told, not just dropped (AC 15); the next page tries again
            if isinstance(e, ModelMissing):
                text = f"Can't load the speech models: {e}."
            else:
                logger.exception("the speech models couldn't be loaded")
                text = "The speech models couldn't be loaded: see the agent's log."
            await websocket.send_json({"type": "error", "text": text})
            await websocket.close(code=1011)  # 1011: the server hit an error
            return
        await pipeline.run(
            websocket, sorted(origins), Conversation(transcriber, synthesizer, write_turn, recipe=recipe)
        )

    return app


class Agent:
    """The agent's web server on `port`, loopback only."""

    def __init__(
        self,
        port: int,
        speech: Callable[[], Speech] = local_speech,
        turn_log: Path | None = None,
        recipe: Recipe = SCRAMBLED_EGGS,  # the built-in one (decision 007); tests pass a shorter one
    ) -> None:
        log = turn_log or Path(log_path(None, os.environ))
        # A message is at most one second of audio (voice.wire); uvicorn refuses anything far larger.
        config = uvicorn.Config(
            make_app(port, speech, log, recipe), host=HOST, port=port, log_level="info", ws_max_size=64 * 1024
        )
        self._server = uvicorn.Server(config)

    @property
    def started(self) -> bool:
        return bool(self._server.started)

    def run(self) -> None:
        self._server.run()

    def stop(self) -> None:
        self._server.should_exit = True


def serve(port: int, recipe: Recipe) -> None:
    Agent(port, recipe=recipe).run()
