"""Small development server for NeuroFlow milestone 1.

It uses Python's standard HTTP server so the first version runs without a
framework installation. The API layer can be replaced by FastAPI in week 3;
the signal module will remain unchanged.
"""

from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app.signal import build_preview


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_ROOT = PROJECT_ROOT / "frontend"


class NeuroFlowHandler(BaseHTTPRequestHandler):
    server_version = "NeuroFlow/0.1"

    def do_GET(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        request = urlparse(self.path)

        if request.path == "/api/health":
            self._send_json({"status": "ok", "service": "neuroflow"})
            return

        if request.path == "/api/eeg/simulated":
            try:
                trial = int(parse_qs(request.query).get("trial", ["0"])[0])
                self._send_json(build_preview(trial))
            except (TypeError, ValueError) as error:
                self._send_json(
                    {"error": str(error)},
                    status=HTTPStatus.BAD_REQUEST,
                )
            return

        self._serve_static(request.path)

    def _send_json(
        self,
        payload: dict[str, object],
        status: HTTPStatus = HTTPStatus.OK,
    ) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, request_path: str) -> None:
        relative_path = "index.html" if request_path == "/" else request_path.lstrip("/")
        candidate = (FRONTEND_ROOT / relative_path).resolve()

        if FRONTEND_ROOT.resolve() not in candidate.parents:
            self.send_error(HTTPStatus.FORBIDDEN)
            return

        if not candidate.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        body = candidate.read_bytes()
        content_type, _ = mimetypes.guess_type(candidate.name)
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), NeuroFlowHandler)
    print(f"NeuroFlow is running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping NeuroFlow...")
    finally:
        server.server_close()


if __name__ == "__main__":
    run()

