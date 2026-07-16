import unittest

import torch

from app.eegnet import EEGNet
from app.eegnet_training import TrainingConfig, prepare_data, train_eegnet


class EEGNetTests(unittest.TestCase):
    def test_forward_shape(self) -> None:
        model = EEGNet()
        output = model(torch.randn(4, 1, 3, 1000))
        self.assertEqual(tuple(output.shape), (4, 2))

    def test_dataset_splits(self) -> None:
        train_set, validation_set, test_set = prepare_data()
        self.assertEqual((len(train_set), len(validation_set), len(test_set)), (48, 16, 16))

    def test_smoke_training(self) -> None:
        result = train_eegnet(TrainingConfig(epochs=2, patience=2))
        self.assertEqual(result["model"], "EEGNet")
        self.assertEqual(result["epochs_ran"], 2)


if __name__ == "__main__":
    unittest.main()

