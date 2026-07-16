import unittest

from app.complete_server import train_complete_baseline
from app.dataset import make_motor_imagery_dataset


class CompleteProjectTests(unittest.TestCase):
    def test_labeled_dataset_shape(self) -> None:
        data, labels, channels = make_motor_imagery_dataset()
        self.assertEqual(data.shape, (80, 3, 1000))
        self.assertEqual(len(labels), 80)
        self.assertEqual(channels, ["C3", "Cz", "C4"])

    def test_training_returns_confusion_matrix(self) -> None:
        result = train_complete_baseline()
        self.assertIn("accuracy", result)
        self.assertEqual(len(result["confusion_matrix"]), 2)
        self.assertEqual(result["train_trials"], 60)
        self.assertEqual(result["test_trials"], 20)

