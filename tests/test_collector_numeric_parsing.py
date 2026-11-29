import json
import os
import unittest
from unittest.mock import patch

from pipeline.collectors import _bam_number, _mef_number, collect_bank_al_maghrib_api


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class TestCollectorNumericParsing(unittest.TestCase):
    def test_bam_and_mef_parsers_reject_overflowing_values(self):
        oversized = "9" * 400
        self.assertIsNone(_bam_number(oversized))
        self.assertIsNone(_mef_number(oversized))

    def test_bam_api_rejects_non_finite_current_rate(self):
        response = FakeResponse([{
            "libDevise": "EUR",
            "coursJour": "NaN",
            "coursVeille": "10.5",
        }])
        with (
            patch.dict(os.environ, {"BKAM_API_KEY": "test-key"}),
            patch("pipeline.collectors.urlopen", return_value=response),
        ):
            items = collect_bank_al_maghrib_api({"currencies": ["EUR"]})

        self.assertEqual(len(items), 1)
        self.assertNotIn("statistics_series", items[0])
        self.assertIn("cours du jour non fini", items[0]["statistics_collection_warnings"][0])

    def test_bam_api_keeps_finite_current_rate_and_drops_invalid_previous(self):
        response = FakeResponse([{
            "libDevise": "EUR",
            "coursJour": "10.5",
            "coursVeille": "Infinity",
        }])
        with (
            patch.dict(os.environ, {"BKAM_API_KEY": "test-key"}),
            patch("pipeline.collectors.urlopen", return_value=response),
        ):
            items = collect_bank_al_maghrib_api({"currencies": ["EUR"]})

        series = next(item["statistics_series"] for item in items if "statistics_series" in item)
        warning = next(item["statistics_collection_warnings"][0] for item in items if "statistics_collection_warnings" in item)
        self.assertEqual(series["latest"]["value"], 10.5)
        self.assertIsNone(series["previous"])
        self.assertEqual(series["history"], [{"year": "Aujourd'hui", "value": 10.5}])
        self.assertIn("cours de la veille non fini", warning)


if __name__ == "__main__":
    unittest.main()
