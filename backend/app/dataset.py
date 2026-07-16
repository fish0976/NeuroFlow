"""Deterministic labeled motor-imagery-like data for the complete MVP."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DatasetConfig:
    trials: int = 80
    channels: int = 3
    sampling_rate: int = 250
    duration_seconds: int = 4
    seed: int = 42

    @property
    def time_points(self) -> int:
        return self.sampling_rate * self.duration_seconds


def make_motor_imagery_dataset(config: DatasetConfig = DatasetConfig()) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Create two classes whose spatial-frequency patterns are learnable."""
    rng = np.random.default_rng(config.seed)
    time = np.arange(config.time_points, dtype=np.float32) / config.sampling_rate
    data = np.zeros((config.trials, config.channels, config.time_points), dtype=np.float32)
    labels = np.array(["left_hand" if i % 2 == 0 else "right_hand" for i in range(config.trials)])
    channels = ["C3", "Cz", "C4"]
    for trial_index, label in enumerate(labels):
        drift = 0.1 * np.sin(2 * np.pi * 0.5 * time + trial_index / 10)
        noise = 0.22 * rng.standard_normal((config.channels, config.time_points))
        rhythm = np.sin(2 * np.pi * 10 * time + trial_index * 0.03)
        if label == "left_hand":
            data[trial_index, 0] = 1.45 * rhythm + drift
            data[trial_index, 2] = 0.45 * rhythm + drift
        else:
            data[trial_index, 0] = 0.45 * rhythm + drift
            data[trial_index, 2] = 1.45 * rhythm + drift
        data[trial_index, 1] = 0.65 * rhythm + drift
        data[trial_index] += noise
    return data, labels, channels

