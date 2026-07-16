import unittest

import numpy as np

from app.model import BandPowerCentroid, train_demo_model
from app.signal import SignalConfig, generate_eeg


class ModelTests(unittest.TestCase):
    def test_demo_training_returns_metrics(self) -> None:
        result = train_demo_model()
        self.assertIn("accuracy", result)
        self.assertEqual(result["train_trials"], 32)
        self.assertEqual(result["test_trials"], 8)

    def test_model_requires_two_classes(self) -> None:
        eeg = generate_eeg(SignalConfig(trials=4))
        with self.assertRaises(ValueError):
            BandPowerCentroid().fit(eeg, np.array(["left"] * 4))

