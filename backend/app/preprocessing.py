"""Small, readable EEG preprocessing functions for the learning MVP."""

from __future__ import annotations

import numpy as np


def standardize_per_channel(eeg: np.ndarray) -> np.ndarray:
    if eeg.ndim != 3:
        raise ValueError("EEG must have shape (trials, channels, time_points)")
    mean = eeg.mean(axis=2, keepdims=True)
    std = eeg.std(axis=2, keepdims=True)
    return (eeg - mean) / (std + 1e-8)


def bandpower_features(eeg: np.ndarray, sampling_rate: int, low: float = 8.0, high: float = 30.0) -> np.ndarray:
    if eeg.ndim != 3:
        raise ValueError("EEG must have shape (trials, channels, time_points)")
    spectrum = np.fft.rfft(eeg, axis=2)
    power = (np.abs(spectrum) ** 2) / eeg.shape[2]
    frequencies = np.fft.rfftfreq(eeg.shape[2], d=1 / sampling_rate)
    mask = (frequencies >= low) & (frequencies <= high)
    return np.log(power[:, :, mask].mean(axis=2) + 1e-8).astype(np.float32)

