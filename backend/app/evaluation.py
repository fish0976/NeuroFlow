"""Evaluation helpers kept separate from the HTTP layer."""

from __future__ import annotations

import numpy as np


def classification_metrics(actual: np.ndarray, predicted: list[str], labels: tuple[str, str]) -> dict[str, object]:
    predicted_array = np.asarray(predicted)
    matrix = [[int(np.sum((actual == row) & (predicted_array == col))) for col in labels] for row in labels]
    f1_values: list[float] = []
    for index in range(2):
        tp = matrix[index][index]
        fp = matrix[1 - index][index]
        fn = matrix[index][1 - index]
        precision = tp / (tp + fp + 1e-8)
        recall = tp / (tp + fn + 1e-8)
        f1_values.append(2 * precision * recall / (precision + recall + 1e-8))
    return {
        "accuracy": round(float(np.mean(actual == predicted_array)), 4),
        "f1_macro": round(float(np.mean(f1_values)), 4),
        "labels": list(labels),
        "confusion_matrix": matrix,
    }

