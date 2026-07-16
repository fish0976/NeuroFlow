"""SQLite persistence for reproducible experiment records."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = ROOT / "data" / "neuroflow.db"


def connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize() -> None:
    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS experiment_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject INTEGER NOT NULL,
                model TEXT NOT NULL,
                train_runs TEXT NOT NULL,
                test_run INTEGER NOT NULL,
                accuracy REAL NOT NULL,
                f1_macro REAL NOT NULL,
                protocol TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(subject, model, protocol)
            )
            """
        )


def sync_benchmark() -> int:
    initialize()
    path = ROOT / "outputs" / "multi_subject_benchmark.json"
    if not path.exists():
        return 0
    benchmark = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for result in benchmark["results"]:
        rows.extend([
            (result["subject"], "CSP + LDA", "4,8", 12, result["csp_accuracy"], result["csp_f1"], benchmark["protocol"]),
            (result["subject"], "EEGNet", "4,8", 12, result["eegnet_accuracy"], result["eegnet_f1"], benchmark["protocol"]),
        ])
    with connect() as connection:
        connection.executemany(
            """
            INSERT INTO experiment_runs(subject, model, train_runs, test_run, accuracy, f1_macro, protocol)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(subject, model, protocol) DO UPDATE SET
                accuracy=excluded.accuracy,
                f1_macro=excluded.f1_macro,
                created_at=CURRENT_TIMESTAMP
            """,
            rows,
        )
    return len(rows)


def list_experiments() -> list[dict[str, object]]:
    initialize()
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM experiment_runs ORDER BY subject, model"
        ).fetchall()
    return [dict(row) for row in rows]

