import unittest

from scripts import validate_bam_monia_live as validator
from scripts.validate_bam_monia_live import index_monia_series


class TestBamMoniaSeriesIndex(unittest.TestCase):
    def _series(self):
        return [
            {"indicator_code": "BAM_MONIA_RATE", "label_fr": "Taux"},
            {"indicator_code": "BAM_MONIA_VOLUME", "label_fr": "Volume"},
        ]

    def test_indexes_expected_series_without_loss(self):
        indexed = index_monia_series(self._series())
        self.assertEqual(set(indexed), {"BAM_MONIA_RATE", "BAM_MONIA_VOLUME"})
        self.assertEqual(indexed["BAM_MONIA_RATE"]["label_fr"], "Taux")

    def test_rejects_duplicate_indicator_code_instead_of_overwriting(self):
        series = self._series()
        series.append({"indicator_code": "BAM_MONIA_RATE", "label_fr": "Taux dupliqué"})
        with self.assertRaisesRegex(RuntimeError, "dupliqué"):
            index_monia_series(series)

    def test_rejects_missing_expected_indicator(self):
        with self.assertRaisesRegex(RuntimeError, "BAM_MONIA_VOLUME"):
            index_monia_series([{"indicator_code": "BAM_MONIA_RATE"}])

    def test_rejects_empty_indicator_code(self):
        with self.assertRaisesRegex(RuntimeError, "ne possède pas de code"):
            index_monia_series([
                {"indicator_code": "BAM_MONIA_RATE"},
                {"indicator_code": ""},
            ])

    def test_summary_counts_observations_across_all_series(self):
        summary = validator.summarize_monia_series([
            {"indicator_code": "BAM_MONIA_RATE", "history": [
                {"year": "2024", "value": 1},
                {"year": "2025", "value": 2},
            ]},
            {"indicator_code": "BAM_MONIA_VOLUME", "history": [
                {"year": "2023", "value": 3},
                {"year": "2024", "value": 4},
                {"year": "2025", "value": 5},
            ]},
        ])
        self.assertEqual(summary["series_count"], 2)
        self.assertEqual(summary["observation_count"], 5)
        self.assertEqual(summary["latest_reference_date"], "2025")


if __name__ == "__main__":
    unittest.main()
