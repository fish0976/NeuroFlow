"""Cross-run CSP + LDA experiment on real PhysioNet EEG."""

from __future__ import annotations

import json
from pathlib import Path

from mne.decoding import CSP
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.pipeline import Pipeline

from app.real_data import ROOT, load_cross_run_split


def run_real_csp(subject: int = 1, output_path: Path | None = None) -> dict[str, object]:
    train_data, train_labels, test_data, test_labels, metadata = load_cross_run_split(subject)
    pipeline = Pipeline([
        ("csp", CSP(n_components=6, reg="ledoit_wolf", log=True, norm_trace=False)),
        ("lda", LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")),
    ])
    pipeline.fit(train_data, train_labels)
    predictions = pipeline.predict(test_data)
    labels = ["left_hand", "right_hand"]
    result: dict[str, object] = {
        **metadata,
        "model": "MNE CSP + scikit-learn LDA",
        "accuracy": round(float(accuracy_score(test_labels, predictions)), 4),
        "f1_macro": round(float(f1_score(test_labels, predictions, average="macro")), 4),
        "confusion_matrix": confusion_matrix(test_labels, predictions, labels=labels).tolist(),
        "labels": labels,
        "actual": test_labels.tolist(),
        "predicted": predictions.tolist(),
    }
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    output = ROOT / "outputs" / "real_csp_subject_1.json"
    metrics = run_real_csp(output_path=output)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))

