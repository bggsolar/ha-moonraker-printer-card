"""Small server that checks pictures for Home Assistant.

It never fetches anything itself: the picture is the body of the request. The model is only in memory
while pictures arrive.
"""

from __future__ import annotations

import hmac
import json
import logging
import multiprocessing
import os
import secrets
import signal
import socket
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multiprocessing.connection import Connection
from multiprocessing.process import BaseProcess
from pathlib import Path

import detector

PORT = 8099
SERVICE = "moonraker_printer_card"
TOKEN_FILE = Path(os.environ.get("TOKEN_FILE", "/data/token"))
NOBODY = 65534
MAX_BYTES = 10 * 1024 * 1024
READ_TIMEOUT = 15
CHECK_TIMEOUT = 60
IDLE = int(os.environ.get("IDLE", "120"))  # seconds without a picture until the model leaves the memory

_LOGGER = logging.getLogger("print_watch")


class Worker:
    """The process with the model; checks one picture at a time."""

    def __init__(self) -> None:
        """Nothing is loaded yet."""
        self._lock = threading.Lock()
        self._process: BaseProcess | None = None
        self._pipe: Connection | None = None
        self._used = 0.0

    def detect(self, picture: bytes) -> list[dict[str, object]]:
        """Start the process if necessary and check the picture."""
        with self._lock:
            if self._process is None:
                _LOGGER.info("Loading the model")
                spawn = multiprocessing.get_context("spawn")
                self._pipe, other = spawn.Pipe()
                self._process = spawn.Process(target=detector.serve, args=(other,), daemon=True)
                self._process.start()
                other.close()
            try:
                self._pipe.send_bytes(picture)
                if not self._pipe.poll(CHECK_TIMEOUT):
                    raise TimeoutError
                error, found = self._pipe.recv()
            except (OSError, EOFError):  # ended, or takes too long
                self._end()
                raise
            finally:
                self._used = time.monotonic()
        if error:
            raise detector.BadPicture(error)
        return found

    def _end(self) -> None:
        process, self._process = self._process, None
        process.kill()
        process.join()
        self._pipe.close()

    def watch(self) -> None:
        """Free the memory when no pictures arrive any more."""
        while True:
            time.sleep(min(10, IDLE))
            with self._lock:
                if self._process and time.monotonic() - self._used >= IDLE:
                    self._end()
                    _LOGGER.info("No pictures for %s s, model unloaded", IDLE)


class Handler(BaseHTTPRequestHandler):
    """GET /health and POST /check."""

    timeout = READ_TIMEOUT
    server_version = "print-watch"
    sys_version = ""
    token = ""
    worker: Worker

    def _answer(self, status: int, data: dict[str, object]) -> None:
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _allowed(self) -> bool:
        given = self.headers.get("Authorization", "").encode("latin-1", "replace")
        if hmac.compare_digest(given, f"Bearer {self.token}".encode()):
            return True
        self.close_connection = True
        self._answer(401, {"error": "token"})
        return False

    def do_GET(self) -> None:
        """Tell whether the server runs."""
        if self._allowed():
            self._answer(200 if self.path == "/health" else 404, {"ok": self.path == "/health"})

    def do_POST(self) -> None:
        """Check the picture in the body."""
        if not self._allowed():
            return
        self.close_connection = True
        length = self.headers.get("Content-Length", "")
        if self.path != "/check" or not length.isascii() or not length.isdigit():
            self._answer(400, {"error": "request"})
            return
        if not 0 < int(length) <= MAX_BYTES:
            self._answer(413, {"error": "size"})
            return
        picture = self.rfile.read(int(length))
        start = time.monotonic()
        try:
            found = self.worker.detect(picture)
        except detector.BadPicture as err:
            self._answer(422, {"error": "picture", "detail": str(err)})
        except Exception:
            _LOGGER.exception("The check failed")
            self._answer(500, {"error": "check"})
        else:
            self._answer(200, {"found": found, "seconds": round(time.monotonic() - start, 2)})

    def log_message(self, format: str, *args: object) -> None:
        """Do not log every picture."""


def token() -> str:
    """Create the token at the first start, then keep it."""
    if TOKEN_FILE.exists() and (known := TOKEN_FILE.read_text().strip()):
        return known
    new = secrets.token_urlsafe(32)
    with os.fdopen(os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as file:
        file.write(new)
    return new


def announce(value: str, supervisor: str) -> None:
    """Tell the integration in Home Assistant the address and the token."""
    config = {"host": socket.gethostname(), "port": PORT, "token": value}
    request = urllib.request.Request(
        "http://supervisor/discovery",
        json.dumps({"service": SERVICE, "config": config}).encode(),
        {"Authorization": f"Bearer {supervisor}", "Content-Type": "application/json"},
    )
    for wait in (2, 5, 15, 30, 60, 0):
        try:
            with urllib.request.urlopen(request, timeout=10):
                _LOGGER.info("Announced to Home Assistant")
                return
        except OSError as err:
            _LOGGER.warning("Home Assistant could not be told: %s", err)
            time.sleep(wait)


def main() -> None:
    """Prepare as root, then serve without any rights."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    Handler.token, Handler.worker = token(), Worker()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    supervisor = os.environ.pop("SUPERVISOR_TOKEN", "")
    os.environ.pop("HASSIO_TOKEN", None)
    if os.getuid() == 0:
        os.setgroups([])
        os.setgid(NOBODY)
        os.setuid(NOBODY)
    if supervisor:
        threading.Thread(target=announce, args=(Handler.token, supervisor), daemon=True).start()
    threading.Thread(target=Handler.worker.watch, daemon=True).start()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit())
    _LOGGER.info("Ready")
    server.serve_forever()


if __name__ == "__main__":
    main()
