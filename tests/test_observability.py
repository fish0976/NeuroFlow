import unittest

from app.observability import summarize_latency


class ObservabilityTests(unittest.TestCase):
    def test_latency_percentiles_are_reported(self) -> None:
        result = summarize_latency([1.0, 2.0, 3.0, 4.0, 10.0])
        self.assertEqual(result["p50_ms"], 3.0)
        self.assertGreater(result["p99_ms"], result["p95_ms"])

    def test_latency_requires_samples(self) -> None:
        with self.assertRaises(ValueError):
            summarize_latency([])


if __name__ == "__main__":
    unittest.main()
