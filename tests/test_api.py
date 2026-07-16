import unittest

from fastapi.testclient import TestClient

from app.api_app import app


class APITests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertEqual(response.json()["version"], "3.0.0")

    def test_benchmark(self) -> None:
        response = self.client.get("/api/benchmark")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["subjects"]), 5)

    def test_source_catalog_separates_ready_and_planned_adapters(self) -> None:
        response = self.client.get("/api/sources")
        self.assertEqual(response.status_code, 200)
        items = {item["id"]: item for item in response.json()["items"]}
        self.assertTrue(items["physionet_replay"]["ready"])
        self.assertTrue(items["mock_hardware"]["ready"])
        self.assertFalse(items["lsl_hardware"]["ready"])


if __name__ == "__main__":
    unittest.main()
