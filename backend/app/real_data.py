"""Load and epoch real public motor-imagery EEG from PhysioNet EEGBCI."""

from __future__ import annotations

import os
from pathlib import Path

import mne
import numpy as np
from mne.datasets import eegbci


ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = ROOT / "data" / "mne"
IMAGERY_RUNS = (4, 8, 12)


def configure_mne_data_path() -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    os.environ["MNE_DATA"] = str(DATA_ROOT)
    mne.set_config("MNE_DATASETS_EEGBCI_PATH", str(DATA_ROOT), set_env=False)


def download_subject(subject: int = 1, runs: tuple[int, ...] = IMAGERY_RUNS) -> list[str]:
    configure_mne_data_path()
    return [str(path) for path in eegbci.load_data(subject, list(runs), path=str(DATA_ROOT), update_path=False)]


def load_run(subject: int, run: int, low: float = 8.0, high: float = 30.0) -> tuple[np.ndarray, np.ndarray, list[str], float]:
    configure_mne_data_path()
    file_path = eegbci.load_data(subject, [run], path=str(DATA_ROOT), update_path=False)[0]
    raw = mne.io.read_raw_edf(file_path, preload=True, verbose="ERROR")
    eegbci.standardize(raw)
    raw.set_montage("standard_1005", on_missing="ignore")
    raw.filter(low, high, fir_design="firwin", verbose="ERROR")
    events, _ = mne.events_from_annotations(raw, event_id={"T1": 1, "T2": 2}, verbose="ERROR")
    epochs = mne.Epochs(
        raw,
        events,
        event_id={"left_hand": 1, "right_hand": 2},
        tmin=0.0,
        tmax=4.0,
        baseline=None,
        preload=True,
        reject_by_annotation=True,
        verbose="ERROR",
    )
    data = epochs.get_data(copy=True).astype(np.float32)
    labels = np.where(epochs.events[:, -1] == 1, "left_hand", "right_hand")
    return data, labels, list(epochs.ch_names), float(epochs.info["sfreq"])


def load_cross_run_split(subject: int = 1) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, dict[str, object]]:
    train_parts = [load_run(subject, run) for run in (4, 8)]
    test_data, test_labels, channels, sampling_rate = load_run(subject, 12)
    train_data = np.concatenate([part[0] for part in train_parts], axis=0)
    train_labels = np.concatenate([part[1] for part in train_parts], axis=0)
    metadata = {
        "dataset": "PhysioNet EEG Motor Movement/Imagery",
        "subject": subject,
        "train_runs": [4, 8],
        "test_run": 12,
        "channels": channels,
        "sampling_rate": sampling_rate,
        "train_shape": list(train_data.shape),
        "test_shape": list(test_data.shape),
        "filter_hz": [8.0, 30.0],
    }
    return train_data, train_labels, test_data, test_labels, metadata

