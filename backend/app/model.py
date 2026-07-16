"""A deliberately simple, inspectable baseline classifier."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.preprocessing import bandpower_features, standardize_per_channel
from app.signal import SignalConfig, generate_eeg


@dataclass
class BandPowerCentroid:
    sampling_rate: int = 250
    low_frequency: float = 8.0
    high_frequency: float = 30.0
    centroids: np.ndarray | None = None
    labels: tuple[str, str] = ("left_hand", "right_hand")

    def fit(self, eeg: np.ndarray, labels: np.ndarray) -> "BandPowerCentroid":
        features = bandpower_features(standardize_per_channel(eeg), self.sampling_rate, self.low_frequency, self.high_frequency)
        classes = np.unique(labels)
        if len(classes) != 2:
            raise ValueError("the demo classifier needs exactly two classes")
        self.labels = (str(classes[0]), str(classes[1]))
        self.centroids = np.vstack([features[labels == value].mean(axis=0) for value in classes])
        return self

    def predict(self, eeg: np.ndarray) -> tuple[list[str], list[dict[str, float]]]:
        if self.centroids is None:
            raise RuntimeError("model is not trained")
        features = bandpower_features(standardize_per_channel(eeg), self.sampling_rate, self.low_frequency, self.high_frequency)
        distances = ((features[:, None, :] - self.centroids[None, :, :]) ** 2).mean(axis=2)
        scores = -distances
        probabilities = np.exp(scores - scores.max(axis=1, keepdims=True))
        probabilities /= probabilities.sum(axis=1, keepdims=True)
        indices = probabilities.argmax(axis=1)
        predictions = [self.labels[index] for index in indices]
        details = [{self.labels[0]: round(float(row[0]), 4), self.labels[1]: round(float(row[1]), 4)} for row in probabilities]
        return predictions, details


def train_demo_model() -> dict[str, object]:
    config = SignalConfig(trials=40, seed=42)
    eeg = generate_eeg(config)
    labels = np.array(["left_hand" if index % 2 == 0 else "right_hand" for index in range(config.trials)])
    split = int(config.trials * 0.8)
    model = BandPowerCentroid(sampling_rate=config.sampling_rate).fit(eeg[:split], labels[:split])
    predictions, probabilities = model.predict(eeg[split:])
    accuracy = float(np.mean(np.array(predictions) == labels[split:]))
    return {"model": "bandpower_centroid_baseline", "features": "log mean power, 8-30 Hz, per channel", "train_trials": split, "test_trials": config.trials - split, "accuracy": round(accuracy, 4), "predictions": predictions, "probabilities": probabilities, "labels": labels[split:].tolist()}

