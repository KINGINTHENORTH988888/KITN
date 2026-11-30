import unittest

from scripts.validate_statistics_data import validate_statistics_dataset


def sample_dataset():
    return {
        "generated_at": "2026-11-27T20:01:29Z",
        "sources": ["Official source"],
        "indicator_count": 1,
        "indicators": [{
            "id": "TEST_1",
            "indicator_code": "TEST_1",
            "label_fr": "Indicateur test",
            "label_ar": "مؤشر تجريبي",
            "unit_fr": "%",
            "category": "test",
            "pole": "test",
            "source_name": "Official source",
            "source_url": "https://example.org/data",
            "history": [
                {"year": 2024, "value": 1.0},
                {"year": "2025-T1", "value": 2.0},
            ],
            "latest": {"year": "2025-T1", "value": 2.0},
            "previous": {"year": 2024, "value": 1.0},
        }],
    }


class NationalStatisticsValidationTests(unittest.TestCase):
    def test_accepts_valid_annual_and_quarterly_periods(self):
        self.assertEqual(validate_statistics_dataset(sample_dataset()), [])

    def test_orders_unpadded_month_periods_chronologically(self):
        data = sample_dataset()
        history = [
            {"year": "2024-M1", "value": 1.0},
            {"year": "2024-M2", "value": 2.0},
            {"year": "2024-M10", "value": 10.0},
        ]
        data["indicators"][0]["history"] = history
        data["indicators"][0]["latest"] = history[-1]
        data["indicators"][0]["previous"] = history[-2]
        self.assertEqual(validate_statistics_dataset(data), [])

    def test_rejects_out_of_order_month_periods(self):
        data = sample_dataset()
        history = [
            {"year": "2024-M1", "value": 1.0},
            {"year": "2024-M10", "value": 10.0},
            {"year": "2024-M2", "value": 2.0},
        ]
        data["indicators"][0]["history"] = history
        data["indicators"][0]["latest"] = history[-1]
        data["indicators"][0]["previous"] = history[-2]
        self.assertTrue(any(
            "not chronological" in error
            for error in validate_statistics_dataset(data)
        ))

    def test_orders_quarters_and_calendar_dates(self):
        for periods in (
            ["2024-T1", "2024-T2", "2024-T4"],
            ["2024-01-31", "2024-02-01", "2024-10-01"],
        ):
            data = sample_dataset()
            history = [{"year": period, "value": index} for index, period in enumerate(periods)]
            data["indicators"][0]["history"] = history
            data["indicators"][0]["latest"] = history[-1]
            data["indicators"][0]["previous"] = history[-2]
            self.assertEqual(validate_statistics_dataset(data), [])

    def test_rejects_indicator_count_mismatch(self):
        data = sample_dataset()
        data["indicator_count"] = 2
        self.assertTrue(any("indicator_count mismatch" in e for e in validate_statistics_dataset(data)))

    def test_rejects_duplicate_ids_and_indicator_codes(self):
        data = sample_dataset()
        data["indicators"].append(dict(data["indicators"][0]))
        data["indicator_count"] = 2
        errors = validate_statistics_dataset(data)
        self.assertTrue(any("id is duplicated" in e for e in errors))
        self.assertTrue(any("indicator_code is duplicated" in e for e in errors))

    def test_rejects_duplicate_history_periods(self):
        data = sample_dataset()
        data["indicators"][0]["history"].append({"year": "2025-T1", "value": 3.0})
        data["indicators"][0]["latest"] = {"year": "2025-T1", "value": 3.0}
        self.assertTrue(any("duplicate periods" in e for e in validate_statistics_dataset(data)))

    def test_rejects_unordered_history(self):
        data = sample_dataset()
        data["indicators"][0]["history"].reverse()
        self.assertTrue(any("not chronological" in e for e in validate_statistics_dataset(data)))

    def test_rejects_latest_observation_mismatch(self):
        data = sample_dataset()
        data["indicators"][0]["latest"]["value"] = 9.0
        self.assertTrue(any("latest does not match" in e for e in validate_statistics_dataset(data)))

    def test_rejects_non_finite_values(self):
        data = sample_dataset()
        data["indicators"][0]["history"][0]["value"] = float("nan")
        self.assertTrue(any("finite number" in e for e in validate_statistics_dataset(data)))

    def test_rejects_extremely_large_integer_without_crashing(self):
        data = sample_dataset()
        data["indicators"][0]["history"][0]["value"] = 10 ** 10000
        errors = validate_statistics_dataset(data)
        self.assertTrue(any("finite number" in e for e in errors))

    def test_rejects_non_https_and_malformed_source_urls(self):
        for invalid_url in ("http://example.org/data", "https:///missing-host", "https://[invalid"):
            data = sample_dataset()
            data["indicators"][0]["source_url"] = invalid_url
            self.assertTrue(
                any("absolute HTTPS URL" in e for e in validate_statistics_dataset(data)),
                msg=f"accepted invalid source URL: {invalid_url}",
            )

    def test_rejects_non_string_source_url(self):
        data = sample_dataset()
        data["indicators"][0]["source_url"] = {"url": "https://example.org"}
        self.assertTrue(any("absolute HTTPS URL" in e for e in validate_statistics_dataset(data)))

    def test_rejects_invalid_generated_timestamp(self):
        data = sample_dataset()
        data["generated_at"] = "not-a-date"
        self.assertTrue(any("ISO-8601" in e for e in validate_statistics_dataset(data)))

    def test_accepts_null_observation_values(self):
        data = sample_dataset()
        data["indicators"][0]["history"][0]["value"] = None
        data["indicators"][0]["previous"]["value"] = None
        self.assertEqual(validate_statistics_dataset(data), [])

    def test_rejects_date_only_and_timezone_naive_generation_timestamps(self):
        for invalid in (
            "2026-11-27",
            "2026-11-27T20:01:29",
            "2026-11-27T20:01:29+14:30",
            "2026-11-27 20:01:29Z",
            "2026-11-27T20:01Z",
        ):
            data = sample_dataset()
            data["generated_at"] = invalid
            self.assertTrue(
                any("explicit timezone" in error for error in validate_statistics_dataset(data)),
                msg=invalid,
            )

    def test_accepts_timezone_aware_generation_timestamp(self):
        data = sample_dataset()
        data["generated_at"] = "2026-11-27T20:01:29+01:00"
        self.assertEqual(validate_statistics_dataset(data), [])


if __name__ == "__main__":
    unittest.main()
