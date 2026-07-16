"""Biomedical EEG quality-control report for public PhysioNet recordings."""

from __future__ import annotations

from functools import lru_cache

import mne
import numpy as np
from mne.datasets import eegbci
from scipy.signal import welch

from app.real_data import DATA_ROOT, configure_mne_data_path


@lru_cache(maxsize=16)
def quality_report(subject: int, run: int = 12) -> dict[str, object]:
    configure_mne_data_path()
    path = eegbci.load_data(subject, [run], path=str(DATA_ROOT), update_path=False)[0]
    raw = mne.io.read_raw_edf(path, preload=True, verbose="ERROR")
    eegbci.standardize(raw)
    data_uv = raw.get_data() * 1_000_000
    sampling_rate = float(raw.info["sfreq"])
    channel_std = data_uv.std(axis=1)
    median_std = float(np.median(channel_std))
    flat_indices = np.where(channel_std < max(0.1, median_std * 0.1))[0]
    noisy_indices = np.where(channel_std > median_std * 5.0)[0]
    abnormal_fraction = float(np.mean(np.abs(data_uv) > 100.0))
    frequencies, psd = welch(data_uv, fs=sampling_rate, nperseg=min(512, data_uv.shape[1]), axis=1)
    total_mask = (frequencies >= 1.0) & (frequencies <= 40.0)
    line_mask = (frequencies >= 59.0) & (frequencies <= 61.0)
    total_power = float(psd[:, total_mask].mean())
    line_power = float(psd[:, line_mask].mean()) if line_mask.any() else 0.0
    line_noise_ratio = line_power / (total_power + 1e-12)
    descriptions = np.asarray(raw.annotations.description)
    left_trials = int(np.sum(descriptions == "T1"))
    right_trials = int(np.sum(descriptions == "T2"))
    selected_channels = [name for name in ("C3", "Cz", "C4") if name in raw.ch_names]
    psd_mask = (frequencies >= 1.0) & (frequencies <= 40.0)
    psd_rows = []
    for channel in selected_channels:
        index = raw.ch_names.index(channel)
        values = 10 * np.log10(psd[index, psd_mask] + 1e-12)
        psd_rows.append({"channel": channel, "values_db": np.round(values, 3).tolist()})
    warnings: list[str] = []
    if len(flat_indices):
        warnings.append("Detected flat or near-flat channels")
    if len(noisy_indices):
        warnings.append("Detected high-variance channels")
    if abnormal_fraction > 0.01:
        warnings.append("More than 1% of samples exceed 100 uV")
    if line_noise_ratio > 0.2:
        warnings.append("Elevated 60 Hz line-noise ratio")
    status = "review" if warnings else "usable_for_research"
    return {
        "dataset": "PhysioNet EEG Motor Movement/Imagery",
        "subject": subject,
        "run": run,
        "status": status,
        "sampling_rate": sampling_rate,
        "duration_seconds": round(float(raw.times[-1]), 2),
        "channel_count": len(raw.ch_names),
        "channels": list(raw.ch_names),
        "left_trials": left_trials,
        "right_trials": right_trials,
        "flat_channels": [raw.ch_names[index] for index in flat_indices],
        "noisy_channels": [raw.ch_names[index] for index in noisy_indices],
        "abnormal_amplitude_fraction": round(abnormal_fraction, 6),
        "median_channel_std_uv": round(median_std, 3),
        "line_noise_60hz_ratio": round(line_noise_ratio, 6),
        "warnings": warnings,
        "psd": {
            "frequencies_hz": np.round(frequencies[psd_mask], 3).tolist(),
            "series": psd_rows,
        },
        "disclaimer": "Research quality-control heuristic; not a clinical assessment.",
    }

