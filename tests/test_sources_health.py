import unittest

from scripts.validate_sources_health import compare_source_health


class TestSourceHealthCoverage(unittest.TestCase):
    def test_detects_enabled_sources_missing_from_stale_report(self):
        result = compare_source_health(
            [{"id": "a", "enabled": True}, {"id": "b", "enabled": True}, {"id": "off", "enabled": False}],
            {"active_sources": 2, "sources": [{"source_id": "a"}]},
        )
        self.assertEqual(result["active_total"], 2)
        self.assertEqual(result["missing_source_ids"], ["b"])
        self.assertEqual(result["unexpected_source_ids"], [])
        self.assertFalse(result["coverage_complete"])

    def test_ignores_disabled_sources(self):
        result = compare_source_health([{"id": "off", "enabled": False}], {"sources": []})
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(result["active_total"], 0)

    def test_detects_duplicate_configured_ids(self):
        result = compare_source_health([{"id": "a"}, {"id": "a"}], {"sources": [{"source_id": "a"}]})
        self.assertEqual(result["duplicate_active_ids"], ["a"])
        self.assertFalse(result["coverage_complete"])

    def test_detects_duplicate_health_rows(self):
        result = compare_source_health([{"id": "a"}], {"sources": [{"source_id": "a"}, {"source_id": "a"}]})
        self.assertEqual(result["duplicate_health_ids"], ["a"])
        self.assertFalse(result["coverage_complete"])

    def test_detects_unexpected_health_rows(self):
        result = compare_source_health([{"id": "a"}], {"sources": [{"source_id": "a"}, {"source_id": "retired"}]})
        self.assertEqual(result["unexpected_source_ids"], ["retired"])
        self.assertFalse(result["coverage_complete"])

    def test_rejects_active_source_without_id(self):
        result = compare_source_health([{"enabled": True}], {"sources": []})
        self.assertEqual(result["active_rows_without_id"], [0])
        self.assertFalse(result["coverage_complete"])

    def test_rejects_inconsistent_declared_active_count(self):
        result = compare_source_health([{"id": "a"}], {"active_sources": 2, "sources": [{"source_id": "a"}]})
        self.assertFalse(result["declared_count_matches"])
        self.assertFalse(result["coverage_complete"])

    def test_accepts_complete_one_to_one_coverage(self):
        result = compare_source_health(
            [{"id": "a"}, {"id": "b"}],
            {"active_sources": 2, "sources": [{"source_id": "a"}, {"source_id": "b"}]},
        )
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(result["missing_source_ids"], [])


if __name__ == "__main__":
    unittest.main()
