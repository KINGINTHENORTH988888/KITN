import unittest

from scripts.audit_statistics_semantics import _period_kind, audit_statistics_semantics


def sample_dataset():
    return {
        "generated_at": "2026-11-27T20:01:29Z",
        "indicator_count": 2,
        "indicators": [
            {
                "id": "A", "indicator_code": "A", "label_fr": "Crédit bancaire",
                "description_fr": "Description A", "description_ar": "وصف",
                "unit_fr": "MDH", "pole": "economy", "source_name": "BAM",
                "source_url": "https://example.org/a", "history": [
                    {"year": str(2017 + i), "value": float(i + 1)} for i in range(8)
                ],
            },
            {
                "id": "B", "indicator_code": "B", "label_fr": "Credit bancaire",
                "description_fr": "Description B", "description_ar": "وصف",
                "unit_fr": "MDH", "pole": "economy", "source_name": "BAM",
                "source_url": "https://example.org/b", "history": [
                    {"year": str(2017 + i), "value": float(i + 1) if i < 7 else 1000.0}
                    for i in range(8)
                ],
            },
        ],
    }


class StatisticsSemanticAuditTests(unittest.TestCase):
    def test_reports_missing_metadata_without_mutating_data(self):
        data = sample_dataset()
        before = repr(data)
        report = audit_statistics_semantics(data)
        self.assertEqual(report["coverage_gaps"]["frequency"], 2)
        self.assertEqual(report["coverage_gaps"]["methodology_note_fr"], 2)
        self.assertEqual(report["safety"]["data_mutated"], False)
        self.assertEqual(repr(data), before)

    def test_identical_labels_are_candidates_not_deleted_duplicates(self):
        report = audit_statistics_semantics(sample_dataset())
        self.assertEqual(report["duplicate_label_review"]["group_count"], 1)
        self.assertEqual(report["duplicate_label_review"]["series_count"], 2)
        self.assertEqual(
            report["duplicate_label_review"]["groups"][0]["action"],
            "manual_semantic_review_only",
        )
        self.assertFalse(report["safety"]["automatic_deduplication"])

    def test_outliers_are_review_candidates_and_values_are_preserved(self):
        report = audit_statistics_semantics(sample_dataset())
        self.assertGreaterEqual(report["outlier_review"]["series_with_candidates"], 1)
        self.assertGreaterEqual(report["outlier_review"]["candidate_observation_count"], 1)
        self.assertTrue(all(
            row["action"] == "manual_review_only"
            for row in report["outlier_review"]["series"]
        ))
        self.assertFalse(report["safety"]["automatic_outlier_removal"])

    def test_counts_null_zero_and_negative_values_separately(self):
        data = sample_dataset()
        data["indicators"][0]["history"][0]["value"] = -1
        data["indicators"][0]["history"][1]["value"] = 0
        data["indicators"][0]["history"][2]["value"] = None
        report = audit_statistics_semantics(data)
        self.assertEqual(report["observations"]["negative"], 1)
        self.assertEqual(report["observations"]["zero"], 1)
        self.assertEqual(report["observations"]["null"], 1)

    def test_rejects_invalid_dataset_and_candidate_limit(self):
        with self.assertRaises(ValueError):
            audit_statistics_semantics([])
        with self.assertRaises(ValueError):
            audit_statistics_semantics(sample_dataset(), max_candidates=0)

    def test_distinguishes_monthly_and_school_year_periods(self):
        self.assertEqual(_period_kind("2024-02"), "monthly")
        self.assertEqual(_period_kind("2024/25"), "school_year")
        self.assertEqual(_period_kind("2024-T2"), "quarterly")
        self.assertEqual(_period_kind("2024-02-29"), "daily")

    def test_rejects_impossible_calendar_periods(self):
        self.assertEqual(_period_kind("2024-13"), "other")
        self.assertEqual(_period_kind("2024-02-30"), "other")
        self.assertEqual(_period_kind("2023-02-29"), "other")
        self.assertEqual(_period_kind("2024/27"), "other")

    def test_reports_malformed_history_rows_periods_and_values(self):
        data = sample_dataset()
        data["indicators"][0]["history"].extend([
            {"year": "2024-13", "value": 1},
            {"year": "2024-01", "value": "not-a-number"},
            "malformed-row",
        ])
        report = audit_statistics_semantics(data)
        self.assertEqual(report["observations"]["invalid_period"], 1)
        self.assertEqual(report["observations"]["invalid_value"], 1)
        self.assertEqual(report["observations"]["invalid_history_rows"], 1)

    def test_rejects_non_finite_and_boolean_observations(self):
        data = sample_dataset()
        data["indicators"][0]["history"].extend([
            {"year": "2025", "value": float("nan")},
            {"year": "2026", "value": float("inf")},
            {"year": "2027", "value": True},
        ])
        report = audit_statistics_semantics(data)
        self.assertEqual(report["observations"]["invalid_value"], 3)
        self.assertEqual(report["observations"]["numeric"], 16)
        self.assertEqual(report["observations"]["zero"], 0)
        self.assertEqual(report["observations"]["negative"], 0)


if __name__ == "__main__":
    unittest.main()
