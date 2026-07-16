import unittest

import numpy as np

from app.signal import SignalConfig, build_preview, generate_eeg


class SignalTests(unittest.TestCase):
    def test_generate_eeg_has_expected_shape_and_type(self) -> None:
        eeg = generate_eeg()
        self.assertEqual(eeg.shape, (10, 3, 1000))
        self.assertEqual(eeg.dtype, np.float32)

    def test_generation_is_reproducible(self) -> None:
        first = generate_eeg(SignalConfig(seed=7))
        second = generate_eeg(SignalConfig(seed=7))
        np.testing.assert_array_equal(first, second)

    def test_preview_rejects_unknown_trial(self) -> None:
        with self.assertRaises(ValueError):
            build_preview(10)


if __name__ == "__main__":
    unittest.main()

