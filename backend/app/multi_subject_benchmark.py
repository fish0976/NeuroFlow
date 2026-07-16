"""Reproducible multi-subject benchmark across CSP+LDA and EEGNet."""

from __future__ import annotations

import json
from pathlib import Path
from statistics import mean, pstdev

from app.real_csp_experiment import run_real_csp
from app.real_eegnet_experiment import run_real_eegnet


def summarize(values: list[float]) -> dict[str, float]:
    return {
        "mean": round(mean(values), 4),
        "std": round(pstdev(values), 4),
        "min": round(min(values), 4),
        "max": round(max(values), 4),
    }


def run_benchmark(
    subjects: tuple[int, ...] = (1, 2, 3, 4, 5),
    output_path: Path | None = None,
    model_dir: Path | None = None,
) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for subject in subjects:
        print(f"[Subject {subject}] CSP + LDA")
        csp = run_real_csp(subject=subject)
        print(f"[Subject {subject}] EEGNet")
        eegnet = run_real_eegnet(subject=subject, epochs=35, patience=6, output_dir=model_dir)
        rows.append({
            "subject": subject,
            "train_trials": csp["train_shape"][0],
            "test_trials": csp["test_shape"][0],
            "csp_accuracy": csp["accuracy"],
            "csp_f1": csp["f1_macro"],
            "eegnet_accuracy": eegnet["accuracy"],
            "eegnet_f1": eegnet["f1_macro"],
            "eegnet_epochs": eegnet["epochs_ran"],
        })
    result: dict[str, object] = {
        "dataset": "PhysioNet EEG Motor Movement/Imagery",
        "subjects": list(subjects),
        "protocol": "Runs 4+8 train, Run 12 test, 8-30 Hz",
        "results": rows,
        "summary": {
            "csp_accuracy": summarize([float(row["csp_accuracy"]) for row in rows]),
            "csp_f1": summarize([float(row["csp_f1"]) for row in rows]),
            "eegnet_accuracy": summarize([float(row["eegnet_accuracy"]) for row in rows]),
            "eegnet_f1": summarize([float(row["eegnet_f1"]) for row in rows]),
        },
    }
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

