"""Interview-ready local server for the NeuroFlow complete MVP."""

from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np

from app.dataset import DatasetConfig, make_motor_imagery_dataset
from app.evaluation import classification_metrics
from app.model import BandPowerCentroid

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"


def train_complete_baseline() -> dict[str, object]:
    data, labels, channels = make_motor_imagery_dataset()
    split = int(len(labels) * 0.75)
    model = BandPowerCentroid(sampling_rate=DatasetConfig().sampling_rate).fit(data[:split], labels[:split])
    predictions, probabilities = model.predict(data[split:])
    metrics = classification_metrics(labels[split:], predictions, model.labels)
    metrics.update({
        "model": "bandpower_centroid_baseline",
        "feature_pipeline": "standardization -> FFT band power 8-30 Hz",
        "channels": channels,
        "train_trials": split,
        "test_trials": len(labels) - split,
        "actual": labels[split:].tolist(),
        "predicted": predictions,
        "probabilities": probabilities,
    })
    return metrics


class CompleteHandler(BaseHTTPRequestHandler):
    server_version = "NeuroFlow/1.0"

    def do_GET(self) -> None:  # noqa: N802
        request = urlparse(self.path)
        if request.path == "/api/health":
            self.send_json({"status": "ok", "version": "1.0"})
        elif request.path == "/api/dataset":
            config = DatasetConfig()
            self.send_json({"name": "NeuroFlow labeled teaching dataset", "shape": [config.trials, config.channels, config.time_points], "sampling_rate": config.sampling_rate, "classes": ["left_hand", "right_hand"]})
        elif request.path == "/api/preview":
            trial = int(parse_qs(request.query).get("trial", ["0"])[0])
            data, labels, channels = make_motor_imagery_dataset()
            self.send_json({"trial": trial, "label": labels[trial], "channels": channels, "sampling_rate": 250, "time": np.arange(data.shape[2]).tolist(), "signals": np.round(data[trial], 4).tolist()})
        else:
            self.serve_static(request.path)

    def do_POST(self) -> None:  # noqa: N802
        if urlparse(self.path).path == "/api/train":
            self.send_json(train_complete_baseline())
        else:
            self.send_json({"error": "route not found"}, HTTPStatus.NOT_FOUND)

    def send_json(self, payload: dict[str, object], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def serve_static(self, path: str) -> None:
        relative = "complete.html" if path == "/" else path.lstrip("/")
        target = (FRONTEND / relative).resolve()
        if FRONTEND.resolve() not in target.parents or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = target.read_bytes()
        content_type, _ = mimetypes.guess_type(target.name)
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run(host: str = "127.0.0.1", port: int = 8002) -> None:
    server = ThreadingHTTPServer((host, port), CompleteHandler)
    print(f"NeuroFlow complete MVP: http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run()

