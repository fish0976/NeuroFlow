import unittest

from app.database import list_experiments, sync_benchmark
from app.quality import quality_report


class QualityDatabaseTests(unittest.TestCase):
    def test_quality_report_has_psd(self) -> None:
        report = quality_report(1)
        self.assertEqual(report["channel_count"], 64)
        self.assertEqual(len(report["psd"]["series"]), 3)

    def test_benchmark_is_persisted(self) -> None:
        self.assertEqual(sync_benchmark(), 10)
        self.assertEqual(len(list_experiments()), 10)


if __name__ == "__main__":
    unittest.main()

