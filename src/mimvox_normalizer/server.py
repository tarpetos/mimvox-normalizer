"""The coordinator's small web service: the training page, and the requests of the PCs that train."""

import hmac
import json
import shutil
import socket
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from ipaddress import ip_address
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlsplit

import numpy as np

from .run import Run, Update

if TYPE_CHECKING:
    from collections.abc import Callable

LARGEST = 256 * 1024**2


def is_address(host: str) -> bool:
    try:
        ip_address(host)
    except ValueError:
        return False
    return True


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address: tuple[str, int], run: Run, token: str, save: Callable[[Run], None]) -> None:
        super().__init__(address, Handler)
        self.run, self.token, self.save = run, token, save


class Handler(BaseHTTPRequestHandler):
    server: Server
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        """Stay quiet: the page shows what happens."""

    def _reply(self, body: bytes, kind: str = "application/json", status: int = HTTPStatus.OK) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, value: object) -> None:
        self._reply(json.dumps(value, ensure_ascii=False).encode())

    def _refuse(self, status: HTTPStatus) -> None:
        self.close_connection = True
        self._reply(json.dumps({"error": status.phrase}).encode(), status=status)

    def _known(self) -> bool:
        given = self.headers.get("Authorization", "").removeprefix("Bearer ")
        return hmac.compare_digest(given.encode(), self.server.token.encode())

    def _here(self) -> bool:
        """The page is open to the local network. The Host check keeps other websites out (DNS rebinding)."""
        host = self.headers.get("Host", "").rsplit(":", 1)[0].lower()
        name = socket.gethostname().lower()
        known = host in {"localhost", name, f"{name}.local"} or is_address(host)
        return known and ip_address(self.client_address[0]).is_private

    def do_GET(self) -> None:
        url, run = urlsplit(self.path), self.server.run
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path in {"/", "/status"}:
            if not self._here() and not self._known():
                self._refuse(HTTPStatus.FORBIDDEN)
            elif url.path == "/":
                self._reply(files(__package__).joinpath("page/index.html").read_bytes(), "text/html; charset=utf-8")
            else:
                self._json(run.status(int(query.get("rounds", 0)), int(query.get("checks", 0))))
        elif not self._known():
            self._refuse(HTTPStatus.FORBIDDEN)
        elif url.path == "/weights":
            self._reply(run.weights.tobytes(), "application/octet-stream")
        elif url.path.startswith("/files/") and (file := run.files.get(url.path.removeprefix("/files/"))):
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Length", str(file["path"].stat().st_size))
            self.end_headers()
            with file["path"].open("rb") as source:
                shutil.copyfileobj(source, self.wfile, 1024**2)
        else:
            self._refuse(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if not self._known():
            self._refuse(HTTPStatus.FORBIDDEN)
            return
        length, run = int(self.headers.get("Content-Length", 0)), self.server.run
        if length > LARGEST:
            self._refuse(HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
            return
        begun = time.monotonic()
        body, path = self.rfile.read(length), urlsplit(self.path).path
        seconds = time.monotonic() - begun
        if path == "/join":
            about = json.loads(body)
            worker = run.join(str(about["name"])[:60], str(about["card"])[:60])
            hashes = {name: file["sha256"] for name, file in run.files.items()}
            self._json({"number": worker.number, "settings": run.settings.__dict__, "files": hashes})
        elif path == "/start":
            number = int(json.loads(body)["number"])
            if number in run.workers:
                self._json(run.start(number))
            else:
                self._refuse(HTTPStatus.GONE)
        elif path == "/leave":
            run.leave(int(json.loads(body)["number"]))
            self._json({})
        elif path == "/check":
            run.checked(json.loads(body))
            self.server.save(run)
            self._json({})
        elif path == "/update":
            about = json.loads(self.headers["X-About"])
            weights = np.frombuffer(body, np.float32)
            if weights.shape != run.weights.shape:
                self._refuse(HTTPStatus.BAD_REQUEST)
                return
            update = Update(int(about["number"]), weights, int(about["places"]), float(about["loss"]))
            taken = run.update(update, int(about["round"]), dict(about["state"]))
            self._json({"taken": taken, "seconds": seconds})
        else:
            self._refuse(HTTPStatus.NOT_FOUND)
