import unittest

import numpy as np

from app.eeg_sources import create_source, list_sources


class EEGSourceTests(unittest.TestCase):
    def test_catalog_marks_real_hardware_as_planned(self) -> None:
        sources = {source["id"]: source for source in list_sources()}
        self.assertTrue(sources["physionet_replay"]["ready"])
        self.assertTrue(sources["mock_hardware"]["simulated"])
        self.assertFalse(sources["lsl_hardware"]["ready"])

    def test_mock_hardware_packet_has_device_envelope(self) -> None:
        source = create_source("mock_hardware")
        epoch = np.zeros((4, 32), dtype=np.float32)
        packet = source.packet(epoch, [0, 1, 2], ["C3", "Cz", "C4"], 0, 16, 7, 0, 160)
        self.assertEqual(packet["device_id"], "NEUROFLOW-MOCK-001")
        self.assertEqual(packet["transport_sequence"], 7)
        self.assertEqual(len(packet["values_uv"]), 3)

    def test_unavailable_source_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            create_source("lsl_hardware")


if __name__ == "__main__":
    unittest.main()
