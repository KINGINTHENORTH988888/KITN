import unittest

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


if __name__ == "__main__":
    unittest.main()
