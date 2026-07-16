import unittest

from app.real_results_server import read_results


class RealResultsTests(unittest.TestCase):
    def test_results_compare_two_models(self) -> None:
        result = read_results()
        self.assertEqual(len(result["models"]), 2)
        self.assertEqual(result["split"]["test_run"], 12)


if __name__ == "__main__":
    unittest.main()

