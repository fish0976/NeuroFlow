import unittest
from unittest.mock import patch

from app.eeg_sources import create_source, list_sources


class CytonAdapterTests(unittest.TestCase):
    def test_cyton_source_is_catalogued_as_live(self) -> None:
        sources = {item["id"]: item for item in list_sources()}
        self.assertIn("openbci_cyton", sources)
        self.assertEqual(sources["openbci_cyton"]["mode"], "live")
        self.assertFalse(sources["openbci_cyton"]["simulated"])

    def test_cyton_adapter_is_lazy(self) -> None:
        source = create_source("openbci_cyton")
        self.assertTrue(source.live)
        self.assertEqual(source.device_id, "OPENBCI-CYTON")
        self.assertEqual(len(source.channel_names), 8)

    def test_cyton_uses_configured_channel_names(self) -> None:
        configured_names = ["C3", "Cz", "C4", "P3", "P4", "O1", "O2", "Fz"]
        with patch.dict(
            "os.environ",
            {"NEUROFLOW_CYTON_CHANNELS": ",".join(configured_names)},
        ):
            source = create_source("openbci_cyton")

        self.assertEqual(source.channel_names, configured_names)

    def test_cyton_transport_is_explicit(self) -> None:
        source = create_source("openbci_cyton")
        self.assertEqual(source.connection, "BrainFlow / serial")

if __name__ == "__main__":
    unittest.main()
