"""Serve the real-data model comparison as JSON and HTML."""

from __future__ import annotations

import json
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from app.complete_server import CompleteHandler, ROOT


def read_results() -> dict[str, object]:
    csp_path = ROOT / "outputs" / "real_csp_subject_1.json"
    eegnet_path = ROOT / "models" / "real_eegnet_subject_1.json"
    if not csp_path.exists() or not eegnet_path.exists():
        raise FileNotFoundError("Run both real-data experiments first")
    csp = json.loads(csp_path.read_text(encoding="utf-8"))
    eegnet = json.loads(eegnet_path.read_text(encoding="utf-8"))
    return {
        "dataset": csp["dataset"],
        "subject": csp["subject"],
        "split": {"train_runs": csp["train_runs"], "test_run": csp["test_run"]},
        "train_shape": csp["train_shape"],
        "test_shape": csp["test_shape"],
        "models": [
            {"name": "CSP + LDA", "accuracy": csp["accuracy"], "f1_macro": csp["f1_macro"], "confusion_matrix": csp["confusion_matrix"]},
            {"name": "EEGNet", "accuracy": eegnet["accuracy"], "f1_macro": eegnet["f1_macro"], "confusion_matrix": eegnet["confusion_matrix"], "epochs": eegnet["epochs_ran"], "parameters": eegnet["parameter_count"]},
        ],
        "conclusion": "On this small cross-run split, CSP + LDA generalizes better than EEGNet.",
    }


class RealResultsHandler(CompleteHandler):
    def do_GET(self) -> None:  # noqa: N802
        if urlparse(self.path).path == "/api/real/results":
            try:
                self.send_json(read_results())
            except FileNotFoundError as error:
                self.send_json({"error": str(error)})
            return
        super().do_GET()


def run(host: str = "127.0.0.1", port: int = 8005) -> None:
    server = ThreadingHTTPServer((host, port), RealResultsHandler)
    print(f"NeuroFlow real results: http://{host}:{port}/real.html")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run()

