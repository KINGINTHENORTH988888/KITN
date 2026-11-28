import json
import unittest
from pathlib import Path

from scripts.validate_regional_statistics import (
    DATA_FILE,
    PUBLIC_FILE,
    validate_public_mirror,
    validate_regional_dataset,
)


class RegionalStatisticsSnapshotTests(unittest.TestCase):
    def test_published_regional_snapshot_passes_structural_validation(self):
        dataset = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        self.assertEqual(validate_regional_dataset(dataset), [])

    def test_published_regional_snapshot_has_byte_identical_public_mirror(self):
        self.assertEqual(validate_public_mirror(DATA_FILE, PUBLIC_FILE), [])

    def test_rejects_declared_series_count_mismatch(self):
        self.assertIn(
            "series_count mismatch: declared 2, actual 0",
            validate_regional_dataset({"series_count": 2, "series": []}),
        )

    def test_rejects_duplicate_series_keys(self):
        series = {
            "id": "same", "series_key": "same", "indicator_code": "TEST",
            "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
            "frequency": "annual", "geography_level": "country",
            "geography_code": "MAR", "geography_name_fr": "Maroc",
            "residence_scope": "all", "source_name": "Source",
            "source_url": "https://example.org/data",
            "history": [{"year": "2024", "value": 1.0}],
            "latest": {"year": "2024", "value": 1.0},
        }
        errors = validate_regional_dataset({"series_count": 2, "series": [series, dict(series)]})
        self.assertTrue(any("series_key is duplicated" in error for error in errors))

    def test_rejects_malformed_and_non_https_source_urls(self):
        for invalid_url in ("http://example.org/data", "https:///missing-host", "https://[invalid"):
            series = {
                "id": "bad-url", "series_key": "bad-url", "indicator_code": "TEST",
                "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
                "frequency": "annual", "geography_level": "country",
                "geography_code": "MAR", "geography_name_fr": "Maroc",
                "residence_scope": "all", "source_name": "Source",
                "source_url": invalid_url,
                "history": [{"year": "2024", "value": 1.0}],
                "latest": {"year": "2024", "value": 1.0},
            }
            errors = validate_regional_dataset({"series_count": 1, "series": [series]})
            self.assertTrue(
                any("absolute HTTPS URL" in error for error in errors),
                msg=f"accepted invalid source URL: {invalid_url}",
            )

    def test_rejects_non_string_source_url(self):
        series = {
            "id": "bad-url-type", "series_key": "bad-url-type", "indicator_code": "TEST",
            "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
            "frequency": "annual", "geography_level": "country",
            "geography_code": "MAR", "geography_name_fr": "Maroc",
            "residence_scope": "all", "source_name": "Source",
            "source_url": {"url": "https://example.org"},
            "history": [{"year": "2024", "value": 1.0}],
            "latest": {"year": "2024", "value": 1.0},
        }
        errors = validate_regional_dataset({"series_count": 1, "series": [series]})
        self.assertTrue(any("absolute HTTPS URL" in error for error in errors))

    def test_rejects_invalid_geography_level_types_without_crashing(self):
        for invalid in ([], {}, True, 1):
            series = {
                "id": "bad-geo", "series_key": "bad-geo", "indicator_code": "TEST",
                "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
                "frequency": "annual", "geography_level": invalid,
                "geography_code": "MAR", "geography_name_fr": "Maroc",
                "residence_scope": "all", "source_name": "Source",
                "source_url": "https://example.org/data",
                "history": [{"year": "2024", "value": 1.0}],
                "latest": {"year": "2024", "value": 1.0},
            }
            errors = validate_regional_dataset({"series_count": 1, "series": [series]})
            self.assertTrue(any("geography_level must be" in error for error in errors))

    def test_rejects_boolean_and_non_finite_observations(self):
        base = {
            "id": "test", "series_key": "test", "indicator_code": "TEST",
            "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
            "frequency": "annual", "geography_level": "country",
            "geography_code": "MAR", "geography_name_fr": "Maroc",
            "residence_scope": "all", "source_name": "Source",
            "source_url": "https://example.org/data",
            "history": [{"year": "2024", "value": True}],
            "latest": {"year": "2024", "value": True},
        }
        errors = validate_regional_dataset({"series_count": 1, "series": [base]})
        self.assertTrue(any("finite number or null" in error for error in errors))

    def test_rejects_percentage_values_outside_zero_to_one_hundred(self):
        for value in (-0.1, 100.01):
            series = {
                "id": "percentage-range", "series_key": "percentage-range", "indicator_code": "TEST",
                "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
                "frequency": "quarterly", "geography_level": "region",
                "geography_code": "TEST_REGION", "geography_name_fr": "Région test",
                "residence_scope": "all", "source_name": "Source",
                "source_url": "https://example.org/data",
                "history": [{"year": "T1/2026", "value": value}],
                "latest": {"year": "T1/2026", "value": value},
            }
            with self.subTest(value=value):
                errors = validate_regional_dataset({"series_count": 1, "series": [series]})
                self.assertTrue(any("between 0 and 100" in error for error in errors))

    def test_rejects_null_observation_without_unavailability_quality_flag(self):
        series = {
            "id": "null-without-flag", "series_key": "null-without-flag", "indicator_code": "TEST",
            "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
            "frequency": "quarterly", "geography_level": "region",
            "geography_code": "TEST_REGION", "geography_name_fr": "Région test",
            "residence_scope": "all", "source_name": "Source",
            "source_url": "https://example.org/data",
            "history": [{"year": "T1/2026", "value": None}],
            "latest": {"year": "T1/2026", "value": None},
        }
        errors = validate_regional_dataset({"series_count": 1, "series": [series]})
        self.assertTrue(any("quality_flag must explain a null observation" in error for error in errors))

    def test_rejects_unhashable_quality_flag_without_crashing(self):
        for flag in ([], {}, True, 1):
            series = {
                "id": "bad-quality-flag", "series_key": "bad-quality-flag", "indicator_code": "TEST",
                "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
                "frequency": "quarterly", "geography_level": "region",
                "geography_code": "TEST_REGION", "geography_name_fr": "Région test",
                "residence_scope": "all", "source_name": "Source",
                "source_url": "https://example.org/data",
                "history": [{"year": "T1/2026", "value": None, "quality_flag": flag}],
                "latest": {"year": "T1/2026", "value": None, "quality_flag": flag},
            }
            with self.subTest(flag=flag):
                errors = validate_regional_dataset({"series_count": 1, "series": [series]})
                self.assertTrue(any("quality_flag must explain a null observation" in error for error in errors))

    def test_accepts_null_observations_with_explicit_suppression_flags(self):
        for flag in ("not_available", "insufficient_significance"):
            series = {
                "id": f"null-{flag}", "series_key": f"null-{flag}", "indicator_code": "TEST",
                "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
                "frequency": "quarterly", "geography_level": "region",
                "geography_code": "TEST_REGION", "geography_name_fr": "Région test",
                "residence_scope": "all", "source_name": "Source",
                "source_url": "https://example.org/data",
                "history": [{"year": "T1/2026", "value": None, "quality_flag": flag}],
                "latest": {"year": "T1/2026", "value": None, "quality_flag": flag},
            }
            with self.subTest(flag=flag):
                self.assertEqual(
                    validate_regional_dataset({"series_count": 1, "series": [series]}),
                    [],
                )

    def test_rejects_unavailable_quality_flag_on_numeric_observation(self):
        series = {
            "id": "numeric-unavailable", "series_key": "numeric-unavailable", "indicator_code": "TEST",
            "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
            "frequency": "quarterly", "geography_level": "region",
            "geography_code": "TEST_REGION", "geography_name_fr": "Région test",
            "residence_scope": "all", "source_name": "Source",
            "source_url": "https://example.org/data",
            "history": [{"year": "T1/2026", "value": 12.5, "quality_flag": "not_available"}],
            "latest": {"year": "T1/2026", "value": 12.5, "quality_flag": "not_available"},
        }
        errors = validate_regional_dataset({"series_count": 1, "series": [series]})
        self.assertTrue(any("cannot mark a numeric observation as unavailable" in error for error in errors))

    def test_rejects_extremely_large_integer_without_crashing(self):
        series = {
            "id": "large", "series_key": "large", "indicator_code": "LARGE",
            "label_fr": "Large", "label_ar": "كبير", "unit_fr": "%",
            "frequency": "annual", "geography_level": "country",
            "geography_code": "MAR", "geography_name_fr": "Maroc",
            "residence_scope": "all", "source_name": "Source",
            "source_url": "https://example.org/data",
            "history": [{"year": "2024", "value": 10 ** 10000}],
            "latest": {"year": "2024", "value": 10 ** 10000},
        }
        errors = validate_regional_dataset({"series_count": 1, "series": [series]})
        self.assertTrue(any("finite number or null" in error for error in errors))

    def test_rejects_non_object_latest_and_previous(self):
        series = {
            "id": "bad-pointers", "series_key": "bad-pointers", "indicator_code": "BAD",
            "label_fr": "Bad pointers", "label_ar": "بيانات غير صالحة", "unit_fr": "%",
            "frequency": "annual", "geography_level": "country",
            "geography_code": "MAR", "geography_name_fr": "Maroc",
            "residence_scope": "all", "source_name": "Source",
            "source_url": "https://example.org/data",
            "history": [{"year": "2024", "value": 1.0}],
            "latest": ["2024", 1.0], "previous": "not-an-observation",
        }
        errors = validate_regional_dataset({"series_count": 1, "series": [series]})
        self.assertTrue(any("latest must be an observation object" in error for error in errors))
        self.assertTrue(any("previous must be an observation object or null" in error for error in errors))

    def test_rejects_duplicate_periods_and_stale_latest(self):
        series = {
            "id": "test", "series_key": "test", "indicator_code": "TEST",
            "label_fr": "Test", "label_ar": "اختبار", "unit_fr": "%",
            "frequency": "annual", "geography_level": "country",
            "geography_code": "MAR", "geography_name_fr": "Maroc",
            "residence_scope": "all", "source_name": "Source",
            "source_url": "https://example.org/data",
            "history": [{"year": "2024", "value": 1.0}, {"year": "2024", "value": 2.0}],
            "latest": {"year": "2024", "value": 1.0},
        }
        errors = validate_regional_dataset({"series_count": 1, "series": [series]})
        self.assertTrue(any("duplicate periods" in error for error in errors))
        self.assertTrue(any("latest does not match" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
