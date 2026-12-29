"""A small web server that answers as Mealie does, for tests with no Mealie. Its recipe is written here."""

import json
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SHARE_ID = "0b0e4c1e-6a51-4c1b-9d3e-2f1a7c5d8e90"
OTHER_ID = "7d9f2a34-1b8c-4e5f-a6d7-c8b9e0f1a2b3"
PORRIDGE = {
    "id": "5c1d7a2e-93b4-4f0a-8e6d-1a2b3c4d5e6f",
    "name": "Porridge",
    "recipeIngredient": [
        {"display": "¹/₂ cup oats", "food": {"name": "oats"}},
        {"display": "1 cup milk", "food": None},
    ],
    "recipeInstructions": [
        {"title": "", "text": "Mix the **oats** and the milk."},
        {"title": "", "text": "Simmer for 5 minutes."},
    ],
}
UNKNOWN = {"detail": {"message": "Token Not Found", "error": True, "exception": None}}


class Handler(BaseHTTPRequestHandler):
    server: Server

    def do_GET(self) -> None:
        self.server.asked.append(self.path)
        if self.server.answer is not None:
            self.server.answer(self)
        elif self.path == f"/api/recipes/shared/{SHARE_ID}":
            self.reply(200, json.dumps(PORRIDGE))
        else:
            self.reply(404, json.dumps(UNKNOWN))

    def reply(self, status: int, body: str, **headers: str) -> None:
        data = body.encode()
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: object) -> None:
        """Nothing is printed for a request."""


class Server(ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), Handler)
        self.asked: list[str] = []
        self.answer: Callable[[Handler], None] | None = None
        self.stopping = threading.Event()

    @property
    def address(self) -> str:
        return f"http://localhost:{self.server_port}"

    def link(self, share_id: str = SHARE_ID) -> str:
        return f"{self.address}/g/home/shared/r/{share_id}"

    def handle_error(self, request: object, client_address: object) -> None:
        """A client that hangs up early, as one past its time does, is no fault."""


@contextmanager
def mealie_server() -> Iterator[Server]:
    server = Server()
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
    thread.start()
    try:
        yield server
    finally:
        server.stopping.set()
        server.shutdown()
        server.server_close()
        thread.join()
