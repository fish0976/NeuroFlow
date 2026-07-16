"""Small, dependency-free helpers for measuring online inference latency."""

from __future__ import annotations

import platform
import sys
from time import perf_counter
from typing import Any

import numpy as np


def summarize_latency(samples_ms: list[float]) -> dict[str, float]:
    """Return the latency statistics normally discussed in system interviews."""
    if not samples_ms:
        raise ValueError("at least one latency sample is required")
    values = np.asarray(samples_ms, dtype=np.float64)
    return {
        "mean_ms": round(float(values.mean()), 3),
        "p50_ms": round(float(np.percentile(values, 50)), 3),
        "p95_ms": round(float(np.percentile(values, 95)), 3),
        "p99_ms": round(float(np.percentile(values, 99)), 3),
        "min_ms": round(float(values.min()), 3),
        "max_ms": round(float(values.max()), 3),
    }


def benchmark_predictor(model: Any, epoch: np.ndarray, iterations: int = 100) -> dict[str, object]:
    """Warm up a fitted model, then benchmark one EEG epoch repeatedly."""
    if iterations < 5:
        raise ValueError("iterations must be at least 5")
    batch = epoch[None]
    for _ in range(5):
        model.predict(batch)

    samples: list[float] = []
    for _ in range(iterations):
        started = perf_counter()
        model.predict(batch)
        samples.append((perf_counter() - started) * 1000)

    summary = summarize_latency(samples)
    summary["throughput_epochs_per_second"] = round(1000 / summary["mean_ms"], 1)
    return {
        "model": "CSP + LDA",
        "device": "CPU",
        "iterations": iterations,
        "input_shape": list(batch.shape),
        "latency": summary,
    }


def runtime_info() -> dict[str, str]:
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.system(),
        "architecture": platform.machine(),
        "executable": sys.executable,
    }
