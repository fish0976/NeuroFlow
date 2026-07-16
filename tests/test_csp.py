import unittest

import numpy as np

from app.csp import CSP
from app.csp_model import CSPClassifier
from app.dataset import make_motor_imagery_dataset


class CSPTests(unittest.TestCase):
    def test_csp_feature_shape(self) -> None:
        data, labels, _ = make_motor_imagery_dataset()
        csp = CSP(n_components=4).fit(data[:20], labels[:20])
        features = csp.transform(data[:20])
        self.assertEqual(features.shape, (20, 4))

    def test_csp_classifier_predicts_all_trials(self) -> None:
        data, labels, _ = make_motor_imagery_dataset()
        model = CSPClassifier(n_components=4).fit(data[:60], labels[:60])
        predictions = model.predict(data[60:])
        self.assertEqual(len(predictions), 20)
        self.assertTrue(set(predictions).issubset({"left_hand", "right_hand"}))


if __name__ == "__main__":
    unittest.main()

