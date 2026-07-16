"""A small two-class Linear Discriminant Analysis classifier."""

from __future__ import annotations

import numpy as np


class LDA:
    def __init__(self) -> None:
        self.mean_ = None
        self.weights_ = None
        self.bias_ = None

    def fit(self, features: np.ndarray, labels: np.ndarray) -> "LDA":
        classes = np.unique(labels)
        if len(classes) != 2:
            raise ValueError("LDA currently supports exactly two classes")
        first, second = (features[labels == value] for value in classes)
        mean_first, mean_second = first.mean(axis=0), second.mean(axis=0)
        centered = np.vstack([first - mean_first, second - mean_second])
        covariance = np.cov(centered, rowvar=False) + np.eye(features.shape[1]) * 1e-5
        self.weights_ = np.linalg.solve(covariance, mean_second - mean_first)
        self.bias_ = -0.5 * float((mean_second + mean_first) @ self.weights_)
        self.mean_ = (str(classes[0]), str(classes[1]))
        return self

    def predict(self, features: np.ndarray) -> list[str]:
        if self.weights_ is None or self.bias_ is None or self.mean_ is None:
            raise RuntimeError("LDA is not fitted")
        scores = features @ self.weights_ + self.bias_
        return [self.mean_[1] if score >= 0 else self.mean_[0] for score in scores]

