"""Optional API server exposing the CSP + LDA comparison endpoint."""

from __future__ import annotations

from http import HTTPStatus
from http.server import ThreadingHTTPServer
from urllib.parse import urlparse

import numpy as np

from app.complete_server import CompleteHandler, FRONTEND
from app.csp_model import CSPClassifier
from app.dataset import DatasetConfig, make_motor_imagery_dataset
from app.evaluation import classification_metrics


def train_csp() -> dict[str, object]:
    data, labels, channels = make_motor_imagery_dataset()
    split = int(len(labels) * 0.75)
    model = CSPClassifier(n_components=4).fit(data[:split], labels[:split])
    predictions = model.predict(data[split:])
    metrics = classification_metrics(labels[split:], predictions, ("left_hand", "right_hand"))
    metrics.update({"model": "CSP + LDA", "channels": channels, "train_trials": split, "test_trials": len(labels) - split})
    return metrics


class CSPHandler(CompleteHandler):
    def do_POST(self) -> None:  # noqa: N802
        if urlparse(self.path).path == "/api/train/csp":
            self.send_json(train_csp())
            return
        super().do_POST()


def run(host: str = "127.0.0.1", port: int = 8003) -> None:
    server = ThreadingHTTPServer((host, port), CSPHandler)
    print(f"NeuroFlow CSP API: http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run()

