"""EEGNet dashboard and inference API."""

from __future__ import annotations

from http import HTTPStatus
from http.server import ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from app.complete_server import CompleteHandler
from app.eegnet_inference import predict_trial, training_summary


class DeepHandler(CompleteHandler):
    def do_GET(self) -> None:  # noqa: N802
        request = urlparse(self.path)
        try:
            if request.path == "/api/eegnet/metrics":
                self.send_json(training_summary())
                return
            if request.path == "/api/eegnet/predict":
                trial = int(parse_qs(request.query).get("trial", ["0"])[0])
                self.send_json(predict_trial(trial))
                return
        except (FileNotFoundError, ValueError) as error:
            self.send_json({"error": str(error)}, HTTPStatus.BAD_REQUEST)
            return
        super().do_GET()


def run(host: str = "127.0.0.1", port: int = 8004) -> None:
    server = ThreadingHTTPServer((host, port), DeepHandler)
    print(f"NeuroFlow EEGNet API: http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run()

