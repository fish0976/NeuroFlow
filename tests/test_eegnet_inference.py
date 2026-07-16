import unittest

from app.eegnet_inference import predict_trial, training_summary


class EEGNetInferenceTests(unittest.TestCase):
    def test_training_summary_is_available(self) -> None:
        summary = training_summary()
        self.assertEqual(summary["model"], "EEGNet")
        self.assertGreater(len(summary["history"]), 0)

    def test_predict_trial_returns_probabilities(self) -> None:
        result = predict_trial(0)
        self.assertIn(result["predicted"], {"left_hand", "right_hand"})
        self.assertAlmostEqual(sum(result["probabilities"].values()), 1.0, places=3)

