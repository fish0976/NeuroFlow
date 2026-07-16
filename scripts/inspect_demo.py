"""Print the data facts a beginner should inspect before training."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.signal import SignalConfig, generate_eeg  # noqa: E402
from app.preprocessing import bandpower_features, standardize_per_channel  # noqa: E402


def main() -> None:
    config = SignalConfig()
    eeg = generate_eeg(config)
    normalized = standardize_per_channel(eeg)
    features = bandpower_features(normalized, config.sampling_rate)

    print("EEG shape:", eeg.shape)
    print("EEG dtype:", eeg.dtype)
    print("Sampling rate:", config.sampling_rate, "Hz")
    print("Duration:", config.duration_seconds, "seconds")
    print("Channel count:", eeg.shape[1])
    print("Time points:", eeg.shape[2])
    print("Normalized mean (first trial):", np.round(normalized[0].mean(axis=1), 4))
    print("Band-power feature shape:", features.shape)


if __name__ == "__main__":
    main()

