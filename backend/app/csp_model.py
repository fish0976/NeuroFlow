"""Composable CSP + LDA baseline."""

from __future__ import annotations

import numpy as np

from app.csp import CSP
from app.lda import LDA


class CSPClassifier:
    def __init__(self, n_components: int = 4) -> None:
        self.csp = CSP(n_components=n_components)
        self.lda = LDA()

    def fit(self, eeg: np.ndarray, labels: np.ndarray) -> "CSPClassifier":
        self.csp.fit(eeg, labels)
        features = self.csp.transform(eeg)
        self.lda.fit(features, labels)
        return self

    def predict(self, eeg: np.ndarray) -> list[str]:
        return self.lda.predict(self.csp.transform(eeg))

