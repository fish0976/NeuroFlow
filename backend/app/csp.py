"""A compact Common Spatial Pattern implementation for two-class EEG."""

from __future__ import annotations

import numpy as np


class CSP:
    """Learn spatial filters that maximize variance contrast between classes."""

    def __init__(self, n_components: int = 2) -> None:
        self.n_components = n_components
        self.filters_: np.ndarray | None = None

    @staticmethod
    def _covariance(epoch: np.ndarray) -> np.ndarray:
        centered = epoch - epoch.mean(axis=1, keepdims=True)
        covariance = centered @ centered.T
        return covariance / (np.trace(covariance) + 1e-8)

    def fit(self, eeg: np.ndarray, labels: np.ndarray) -> "CSP":
        if eeg.ndim != 3:
            raise ValueError("EEG must have shape (trials, channels, time_points)")
        classes = np.unique(labels)
        if len(classes) != 2:
            raise ValueError("CSP currently supports exactly two classes")
        class_covariances = [
            np.mean([self._covariance(epoch) for epoch in eeg[labels == value]], axis=0)
            for value in classes
        ]
        composite = class_covariances[0] + class_covariances[1]
        eigenvalues, eigenvectors = np.linalg.eigh(composite)
        order = np.argsort(eigenvalues)[::-1]
        eigenvalues = eigenvalues[order]
        eigenvectors = eigenvectors[:, order]
        whitening = eigenvectors @ np.diag(1.0 / np.sqrt(eigenvalues + 1e-8)) @ eigenvectors.T
        s1 = whitening @ class_covariances[0] @ whitening.T
        _, rotation = np.linalg.eigh(s1)
        full_filters = rotation.T @ whitening
        edge_count = max(1, self.n_components // 2)
        selected = np.r_[np.arange(edge_count), np.arange(-edge_count, 0)]
        self.filters_ = full_filters[selected]
        return self

    def transform(self, eeg: np.ndarray) -> np.ndarray:
        if self.filters_ is None:
            raise RuntimeError("CSP is not fitted")
        projected = np.einsum("fc,nct->nft", self.filters_, eeg)
        variance = projected.var(axis=2)
        return np.log(variance / (variance.sum(axis=1, keepdims=True) + 1e-8) + 1e-8)

