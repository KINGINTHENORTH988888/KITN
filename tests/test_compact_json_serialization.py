import json
import unittest

from pipeline.run_pipeline import _compact_json


class CompactJsonSerializationTests(unittest.TestCase):
    def test_compact_serialization_preserves_nested_historical_observations(self):
        payload = {
            "indicator_count": 1,
            "indicators": [{
                "indicator_code": "TEST",
                "history": [{"year": str(year), "value": year / 10} for year in range(2000, 2026)],
            }],
        }
        serialized = _compact_json(payload)
        self.assertEqual(json.loads(serialized), payload)
        self.assertEqual(len(json.loads(serialized)["indicators"][0]["history"]), 26)
        self.assertNotIn(": ", serialized)
        self.assertNotIn(", ", serialized)


if __name__ == "__main__":
    unittest.main()
