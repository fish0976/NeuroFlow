"""Synthetic EEG generation for the first learning milestone.

The public API deliberately returns plain Python objects so it can later be
used from FastAPI without changing the signal-processing code.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


CHANNEL_NAMES = ("C3", "Cz", "C4")


@dataclass(frozen=True)
class SignalConfig:
    trials: int = 10
    channels: int = 3
    sampling_rate: int = 250
    duration_seconds: int = 4
    seed: int = 42

    @property
    def time_points(self) -> int:
        return self.sampling_rate * self.duration_seconds


def generate_eeg(config: SignalConfig = SignalConfig()) -> np.ndarray:
    """Return EEG with shape: trials x channels x time_points."""

    if config.channels != len(CHANNEL_NAMES):
        raise ValueError(f"This demo expects {len(CHANNEL_NAMES)} channels")

    rng = np.random.default_rng(config.seed)
    time = np.arange(config.time_points, dtype=np.float32) / config.sampling_rate
    frequencies = (10.0, 12.0, 20.0)
    eeg = np.zeros(
        (config.trials, config.channels, config.time_points),
        dtype=np.float32,
    )

    for trial_index in range(config.trials):
        phase = trial_index * 0.08
        for channel_index, frequency in enumerate(frequencies):
            rhythm = np.sin(2 * np.pi * frequency * time + phase)
            slow_drift = 0.18 * np.sin(2 * np.pi * 1.2 * time)
            noise = 0.32 * rng.standard_normal(config.time_points)
            eeg[trial_index, channel_index] = rhythm + slow_drift + noise

    return eeg


def build_preview(trial_index: int = 0) -> dict[str, object]:
    """Build a compact JSON-ready preview for the frontend."""

    config = SignalConfig()
    eeg = generate_eeg(config)
    if not 0 <= trial_index < config.trials:
        raise ValueError(f"trial must be between 0 and {config.trials - 1}")

    trial = eeg[trial_index]
    time = np.arange(config.time_points, dtype=np.float32) / config.sampling_rate

    return {
        "dataset": "Synthetic motor-imagery learning signal",
        "shape": list(eeg.shape),
        "dimension_labels": ["trials", "channels", "time_points"],
        "sampling_rate": config.sampling_rate,
        "duration_seconds": config.duration_seconds,
        "trial_index": trial_index,
        "channels": list(CHANNEL_NAMES),
        "time": np.round(time, 4).tolist(),
        "signals": np.round(trial, 4).tolist(),
        "statistics": [
            {
                "channel": name,
                "mean": round(float(values.mean()), 4),
                "std": round(float(values.std()), 4),
            }
            for name, values in zip(CHANNEL_NAMES, trial, strict=True)
        ],
    }

