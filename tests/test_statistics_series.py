import unittest

from pipeline.run_pipeline import _carry_forward_regional_statistics_series, _carry_forward_statistics_series, _merge_regional_statistics_series, _merge_statistics_series, _merge_valid_statistics_series, _statistics_period_sort_key, _regional_previous_numeric_point
from pipeline.collectors import _bam_ckan_number, _bam_ckan_period, _bam_ckan_series_from_rows, _split_xlsx_sheets
from pipeline.run_pipeline import _is_superseded_legacy_bam_series, _is_valid_statistics_series


class TestStatisticsSeriesMerge(unittest.TestCase):
    def test_merge_preserves_older_observations_and_uses_new_values_for_revised_periods(self):
        existing = {
            "indicator_code": "TEST_INDICATOR",
            "label_fr": "Ancien libellé",
            "history": [
                {"year": "2020", "value": 10},
                {"year": "2021", "value": 20},
                {"year": "2022", "value": 30},
            ],
            "latest": {"year": "2022", "value": 30},
            "previous": {"year": "2021", "value": 20},
            "source_name": "Source officielle",
            "last_successful_collection_at": "2026-10-01T00:00:00Z",
        }
        incoming = {
            "indicator_code": "TEST_INDICATOR",
            "label_fr": "Libellé actualisé",
            "history": [
                {"year": "2021", "value": 21},
                {"year": "2023", "value": 40},
            ],
            "latest": {"year": "2023", "value": 40},
            "previous": {"year": "2022", "value": 30},
            "source_name": "Source officielle",
        }

        merged = _merge_statistics_series(existing, incoming, "2026-11-27T04:00:00Z")

        self.assertEqual(
            merged["history"],
            [
                {"year": "2020", "value": 10},
                {"year": "2021", "value": 21},
                {"year": "2022", "value": 30},
                {"year": "2023", "value": 40},
            ],
        )
        self.assertEqual(merged["latest"], {"year": "2023", "value": 40})
        self.assertEqual(merged["previous"], {"year": "2022", "value": 30})
        self.assertEqual(merged["label_fr"], "Libellé actualisé")
        self.assertEqual(merged["last_successful_collection_at"], "2026-11-27T04:00:00Z")
        self.assertEqual(merged["collection_status"], "collected")

    def test_merge_keeps_existing_metadata_when_incoming_fields_are_empty(self):
        existing = {
            "indicator_code": "TEST_INDICATOR",
            "description_fr": "Définition officielle conservée",
            "history": [{"year": "2024", "value": 12}],
        }
        incoming = {
            "indicator_code": "TEST_INDICATOR",
            "description_fr": "",
            "source_url": None,
            "history": [{"year": "2025", "value": 13}],
        }

        merged = _merge_statistics_series(existing, incoming, "2026-11-27T04:00:00Z")

        self.assertEqual(merged["description_fr"], "Définition officielle conservée")
        self.assertNotIn("source_url", merged)
        self.assertEqual([point["year"] for point in merged["history"]], ["2024", "2025"])

    def test_daily_period_labels_are_sorted_chronologically(self):
        collected_at = "2026-11-27T04:00:00Z"
        periods = ["Aujourd'hui", "Veille", "2026-11-25"]
        ordered = sorted(periods, key=lambda value: _statistics_period_sort_key(value, collected_at))
        self.assertEqual(ordered, ["2026-11-25", "Veille", "Aujourd'hui"])

    def test_period_sorting_supports_observations_before_2000(self):
        collected_at = "2026-11-27T04:00:00Z"
        periods = ["2000-01", "1998", "1999-T4", "2001-02-03", "2026"]
        ordered = sorted(periods, key=lambda value: _statistics_period_sort_key(value, collected_at))
        self.assertEqual(ordered, ["1998", "1999-T4", "2000-01", "2001-02-03", "2026"])

    def test_invalid_calendar_period_does_not_crash_history_sorting(self):
        collected_at = "2026-11-27T04:00:00Z"
        periods = ["2026-02-31", "2026-02-01", "2025-13"]
        ordered = sorted(periods, key=lambda value: _statistics_period_sort_key(value, collected_at))
        self.assertEqual(ordered[0], "2026-02-01")
        self.assertEqual(set(ordered[1:]), {"2026-02-31", "2025-13"})

    def test_merge_keeps_pre_2000_history_before_recent_observations(self):
        existing = {
            "indicator_code": "LONG_RUNNING_INDICATOR",
            "history": [
                {"year": "1998", "value": 18},
                {"year": "1999", "value": 19},
                {"year": "2000", "value": 20},
                {"year": "2024", "value": 24},
            ],
            "latest": {"year": "2024", "value": 24},
        }
        incoming = {
            "indicator_code": "LONG_RUNNING_INDICATOR",
            "history": [{"year": "2025", "value": 25}],
            "latest": {"year": "2025", "value": 25},
        }

        merged = _merge_statistics_series(existing, incoming, "2026-11-27T04:00:00Z")

        self.assertEqual(
            [point["year"] for point in merged["history"]],
            ["1998", "1999", "2000", "2024", "2025"],
        )
        self.assertEqual(merged["latest"], {"year": "2025", "value": 25})

    def test_merge_uses_previous_published_history_even_when_current_series_exists(self):
        old = {
            "indicator_code": "BAM_MONIA_RATE",
            "history": [
                {"year": "2026-11-24", "value": 2.1},
                {"year": "2026-11-25", "value": 2.2},
                {"year": "2026-11-26", "value": 2.3},
            ],
            "latest": {"year": "2026-11-26", "value": 2.3},
        }
        current = {
            "indicator_code": "BAM_MONIA_RATE",
            "history": [
                {"year": "2026-11-26", "value": 2.35},
                {"year": "2026-11-27", "value": 2.4},
            ],
            "latest": {"year": "2026-11-27", "value": 2.4},
            "previous": {"year": "2026-11-26", "value": 2.35},
        }

        merged = _merge_statistics_series(old, current, "2026-11-27T04:00:00Z")

        self.assertEqual(
            merged["history"],
            [
                {"year": "2026-11-24", "value": 2.1},
                {"year": "2026-11-25", "value": 2.2},
                {"year": "2026-11-26", "value": 2.35},
                {"year": "2026-11-27", "value": 2.4},
            ],
        )

    def test_older_incoming_latest_does_not_replace_a_newer_published_observation(self):
        existing = {
            "indicator_code": "TEST_INDICATOR",
            "history": [
                {"year": "2020", "value": 10},
                {"year": "2025", "value": 50},
            ],
            "latest": {"year": "2025", "value": 50},
            "previous": {"year": "2020", "value": 10},
        }
        incoming = {
            "indicator_code": "TEST_INDICATOR",
            "history": [
                {"year": "2021", "value": 20},
                {"year": "2022", "value": 30},
            ],
            "latest": {"year": "2022", "value": 30},
            "previous": {"year": "2021", "value": 20},
        }

        merged = _merge_statistics_series(existing, incoming, "2026-11-27T04:00:00Z")

        self.assertEqual(merged["latest"], {"year": "2025", "value": 50})
        self.assertEqual(merged["previous"], {"year": "2022", "value": 30})

    def test_summary_pointers_cannot_overwrite_history_or_inject_stale_periods(self):
        incoming = {
            "indicator_code": "TEST_POINTER_CONSISTENCY",
            "history": [
                {"year": "2024", "value": 10.0},
                {"year": "2025", "value": 20.0, "quality_flag": "verified"},
            ],
            # These summary fields conflict with the authoritative history:
            # latest changes the 2025 value and previous points to an absent 2023.
            "latest": {"year": "2025", "value": 999.0},
            "previous": {"year": "2023", "value": 3.0},
        }

        merged = _merge_statistics_series(
            None, incoming, "2026-11-28T23:00:00Z"
        )

        self.assertEqual(
            merged["history"],
            [
                {"year": "2024", "value": 10.0},
                {"year": "2025", "value": 20.0, "quality_flag": "verified"},
            ],
        )
        self.assertEqual(merged["latest"], {"year": "2025", "value": 20.0, "quality_flag": "verified"})
        self.assertEqual(merged["previous"], {"year": "2024", "value": 10.0})

    def test_single_point_history_drops_future_or_stale_previous_pointer(self):
        incoming = {
            "indicator_code": "TEST_STALE_PREVIOUS",
            "history": [{"year": "2025", "value": 50.0}],
            "latest": {"year": "2025", "value": 50.0},
            "previous": {"year": "2027", "value": 70.0},
        }
        existing = {
            "indicator_code": "TEST_STALE_PREVIOUS",
            "history": [{"year": "2024", "value": 40.0}],
            "previous": {"year": "2023", "value": 30.0},
        }

        merged = _merge_statistics_series(
            existing, incoming, "2026-11-28T23:00:00Z"
        )

        self.assertEqual(
            merged["history"],
            [
                {"year": "2024", "value": 40.0},
                {"year": "2025", "value": 50.0},
            ],
        )
        self.assertEqual(merged["latest"], {"year": "2025", "value": 50.0})
        self.assertEqual(merged["previous"], {"year": "2024", "value": 40.0})

    def test_history_period_whitespace_is_normalized(self):
        incoming = {
            "indicator_code": "TEST_PERIOD_NORMALIZATION",
            "history": [
                {"year": " 2024 ", "value": 10.0},
                {"year": "2025", "value": 11.0},
            ],
        }

        merged = _merge_statistics_series(
            None, incoming, "2026-11-28T23:00:00Z"
        )

        self.assertEqual(
            [point["year"] for point in merged["history"]],
            ["2024", "2025"],
        )

    def test_single_point_daily_history_still_accepts_earlier_previous_pointer(self):
        incoming = {
            "indicator_code": "BAM_FX_EUR",
            "history": [{"year": "Aujourd'hui", "value": 10.5}],
            "latest": {"year": "Aujourd'hui", "value": 10.5},
            "previous": {"year": "Veille", "value": 10.4},
        }

        merged = _merge_statistics_series(
            None, incoming, "2026-11-28T23:00:00Z"
        )

        self.assertEqual(
            merged["history"],
            [
                {"year": "Veille", "value": 10.4},
                {"year": "Aujourd'hui", "value": 10.5},
            ],
        )
        self.assertEqual(merged["latest"]["value"], 10.5)
        self.assertEqual(merged["previous"]["value"], 10.4)

    def test_daily_previous_point_is_kept_and_sorted_before_today(self):
        incoming = {
            "indicator_code": "BAM_FX_EUR",
            "history": [{"year": "Aujourd'hui", "value": 10.5}],
            "latest": {"year": "Aujourd'hui", "value": 10.5},
            "previous": {"year": "Veille", "value": 10.4},
        }

        merged = _merge_statistics_series(None, incoming, "2026-11-27T04:00:00Z")

        self.assertEqual(
            merged["history"],
            [
                {"year": "Veille", "value": 10.4},
                {"year": "Aujourd'hui", "value": 10.5},
            ],
        )
        self.assertEqual(merged["latest"], {"year": "Aujourd'hui", "value": 10.5})
        self.assertEqual(merged["previous"], {"year": "Veille", "value": 10.4})

    def test_legacy_bam_series_is_replaced_by_sheet_specific_series(self):
        legacy = {
            "indicator_code": "BAM_CKAN_COMPTE_ACTIF",
            "dataset_name": "Compte de patrimoine des OPCVM",
            "label_fr": "Autres sociétés financières",
        }
        current = {
            "BAM_CKAN_COMPTE_ACTIF_SHEET_1": {
                "indicator_code": "BAM_CKAN_COMPTE_ACTIF_SHEET_1",
                "dataset_name": "Compte de patrimoine des OPCVM",
                "label_fr": "Autres sociétés financières",
                "sheet_name": "Actif",
                "source_position": "L2",
            },
            "BAM_CKAN_COMPTE_ACTIF_SHEET_2": {
                "indicator_code": "BAM_CKAN_COMPTE_ACTIF_SHEET_2",
                "dataset_name": "Compte de patrimoine des OPCVM",
                "label_fr": "Autres sociétés financières",
                "sheet_name": "Passif",
                "source_position": "L3",
            },
        }
        self.assertTrue(_is_superseded_legacy_bam_series(legacy, current))
        self.assertTrue(_is_superseded_legacy_bam_series({**legacy, "sheet_name": "Actif"}, current))
        self.assertFalse(_is_superseded_legacy_bam_series({**legacy, "source_position": "L2"}, current))
        self.assertFalse(_is_superseded_legacy_bam_series({**legacy, "label_fr": "Banques"}, current))

    def test_bam_ckan_parser_recognizes_semester_periods(self):
        self.assertEqual(_bam_ckan_period("1er semestre 2023"), "2023-S1")
        self.assertEqual(_bam_ckan_period("2e semestre 2023"), "2023-S2")
        self.assertEqual(_bam_ckan_period("S1 2024"), "2024-S1")
        rows = [
            ["Encours en MDH"],
            ["Indicateur", "1er semestre 2023", "2e semestre 2023"],
            ["Actif", "100", "110"],
        ]
        items = _bam_ckan_series_from_rows(
            rows,
            {"title": "Compte de patrimoine OPCI", "notes": ""},
            {"url": "https://data.gov.ma/opci.xlsx", "name": "opci.xlsx"},
        )
        self.assertEqual(len(items), 1)
        series = items[0]["statistics_series"]
        self.assertEqual([point["year"] for point in series["history"]], ["2023-S1", "2023-S2"])
        self.assertTrue(_is_valid_statistics_series(series))

    def test_semester_periods_sort_chronologically(self):
        periods = ["2024-S2", "2023-S2", "2024-S1", "2023-S1"]
        ordered = sorted(periods, key=lambda value: _statistics_period_sort_key(value, "2026-11-28T00:00:00Z"))
        self.assertEqual(ordered, ["2023-S1", "2023-S2", "2024-S1", "2024-S2"])

    def test_bam_ckan_number_parser_respects_french_and_english_decimal_conventions(self):
        cases = {
            "1.234,56": 1234.56,
            "1,234.56": 1234.56,
            "1 234,56": 1234.56,
            "1\u202f234,56": 1234.56,
            "(1.234,56)": -1234.56,
            "5,25 %": 5.25,
            "1,23": 1.23,
            "1.234": 1.234,
            "—": None,
            "n.d.": None,
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(_bam_ckan_number(raw), expected)

    def test_bam_ckan_disambiguates_repeated_labels_within_one_worksheet(self):
        rows = [
            ["Encours en MDH"],
            ["Indicateur", "2024", "2025"],
            ["Actif"],
            ["Autres sociétés financières", "100", "110"],
            ["Passif"],
            ["Autres sociétés financières", "200", "220"],
        ]
        items = _bam_ckan_series_from_rows(
            rows,
            {"title": "Compte de patrimoine", "notes": ""},
            {"url": "https://data.gov.ma/compte.xlsx", "name": "compte.xlsx"},
            sheet_name="Compte",
        )
        self.assertEqual(len(items), 2)
        first, second = [item["statistics_series"] for item in items]
        self.assertNotEqual(first["indicator_code"], second["indicator_code"])
        self.assertEqual(first["source_position"], "L4")
        self.assertEqual(second["source_position"], "L6")
        self.assertEqual(first["context_fr"], "Actif")
        self.assertEqual(second["context_fr"], "Passif")
        self.assertEqual([first["latest"]["value"], second["latest"]["value"]], [110.0, 220.0])

    def test_bam_ckan_keeps_worksheet_units_separate(self):
        combined_rows = [
            ["Encours monétaires — en MDH"],
            ["Indicateur", "2024", "2025"],
            ["Autres sociétés financières", "100", "110"],
            [],
            ["Taux — en %"],
            ["Indicateur", "2024", "2025"],
            ["Autres sociétés financières", "5.2", "5.3"],
        ]

        sheets = _split_xlsx_sheets(combined_rows)
        self.assertEqual(len(sheets), 2)

        dataset = {"title": "Jeu BAM", "notes": ""}
        resource = {"url": "https://data.gov.ma/resource.xlsx", "name": "resource.xlsx"}
        monetary = _bam_ckan_series_from_rows(sheets[0], dataset, resource, sheet_name="Encours")
        rates = _bam_ckan_series_from_rows(sheets[1], dataset, resource, sheet_name="Taux")

        self.assertEqual(len(monetary), 1)
        self.assertEqual(len(rates), 1)
        self.assertEqual(monetary[0]["statistics_series"]["unit_fr"], "MDH")
        self.assertNotEqual(monetary[0]["statistics_series"]["indicator_code"], rates[0]["statistics_series"]["indicator_code"])
        self.assertEqual(monetary[0]["statistics_series"]["sheet_name"], "Encours")
        self.assertEqual(rates[0]["statistics_series"]["sheet_name"], "Taux")
        self.assertEqual(rates[0]["statistics_series"]["unit_fr"], "%")
        self.assertEqual(monetary[0]["statistics_series"]["history"][-1]["value"], 110.0)
        self.assertEqual(rates[0]["statistics_series"]["history"][-1]["value"], 5.3)

    def test_invalid_new_ckan_metadata_does_not_replace_a_valid_published_series(self):
        existing = {
            "indicator_code": "BAM_CKAN_TEST",
            "unit_fr": "MDH",
            "history": [
                {"year": "2024", "value": 100},
                {"year": "2025", "value": 110},
            ],
            "latest": {"year": "2025", "value": 110},
        }
        invalid_incoming = {
            "indicator_code": "BAM_CKAN_TEST",
            "unit_fr": "Unité non précisée",
            "history": [
                {"year": "2025", "value": 111},
                {"year": "2026", "value": 120},
            ],
            "latest": {"year": "2026", "value": 120},
        }

        merged = _merge_valid_statistics_series(
            existing, invalid_incoming, "2026-11-27T04:00:00Z"
        )

        self.assertIsNone(merged)
        self.assertEqual(existing["unit_fr"], "MDH")
        self.assertEqual(existing["latest"], {"year": "2025", "value": 110})

    def test_invalid_new_ckan_observation_does_not_poison_valid_history(self):
        existing = {
            "indicator_code": "BAM_CKAN_TEST",
            "unit_fr": "MDH",
            "history": [
                {"year": "2024", "value": 100},
                {"year": "2025", "value": 110},
            ],
            "latest": {"year": "2025", "value": 110},
        }
        invalid_incoming = {
            "indicator_code": "BAM_CKAN_TEST",
            "unit_fr": "MDH",
            "history": [
                {"year": "2025", "value": 111},
                {"year": "2099", "value": 120},
            ],
            "latest": {"year": "2099", "value": 120},
        }

        merged = _merge_valid_statistics_series(
            existing, invalid_incoming, "2026-11-27T04:00:00Z"
        )

        self.assertIsNone(merged)
        self.assertEqual(existing["latest"], {"year": "2025", "value": 110})

    def test_generic_series_rejects_boolean_and_non_finite_incoming_observations(self):
        for invalid_value in (True, False, float("inf"), float("-inf"), float("nan"), "12.5"):
            incoming = {
                "indicator_code": "GENERIC_TEST_INDICATOR",
                "history": [
                    {"year": "2024", "value": 10.0},
                    {"year": "2025", "value": invalid_value},
                ],
            }
            with self.subTest(value=invalid_value):
                self.assertIsNone(
                    _merge_valid_statistics_series(
                        None, incoming, "2026-11-28T12:00:00Z"
                    )
                )

    def test_generic_merge_sanitizes_old_history_but_preserves_explicit_nulls(self):
        existing = {
            "indicator_code": "GENERIC_TEST_INDICATOR",
            "history": [
                {"year": "2022", "value": 12.0},
                {"year": "2023", "value": True},
                {"year": "2024", "value": "12.5"},
                {"year": "2025", "value": None, "quality_flag": "not_available"},
                {"year": "2025-06", "value": float("inf")},
            ],
        }
        incoming = {
            "indicator_code": "GENERIC_TEST_INDICATOR",
            "history": [{"year": "2026", "value": 14.0}],
        }

        merged = _merge_valid_statistics_series(
            existing, incoming, "2026-11-28T12:00:00Z"
        )

        self.assertEqual(
            [(point["year"], point["value"]) for point in merged["history"]],
            [("2022", 12.0), ("2025", None), ("2026", 14.0)],
        )
        self.assertEqual(merged["previous"]["year"], "2025")
        self.assertIsNone(merged["previous"]["value"])

    def test_generic_merge_keeps_incoming_unavailable_observation(self):
        incoming = {
            "indicator_code": "GENERIC_TEST_INDICATOR",
            "history": [
                {"year": "2025", "value": 13.0},
                {"year": "2026", "value": None, "quality_flag": "insufficient_significance"},
            ],
            "latest": {
                "year": "2026",
                "value": None,
                "quality_flag": "insufficient_significance",
            },
        }

        merged = _merge_valid_statistics_series(
            None, incoming, "2026-11-28T12:00:00Z"
        )

        self.assertEqual(merged["latest"]["year"], "2026")
        self.assertIsNone(merged["latest"]["value"])
        self.assertEqual(merged["latest"]["quality_flag"], "insufficient_significance")
        self.assertEqual(len(merged["history"]), 2)

    def test_generic_series_rejects_non_scalar_or_boolean_period_values(self):
        for invalid_period in (True, False, [], {"year": "2025"}, 2025.0):
            incoming = {
                "indicator_code": "GENERIC_INVALID_PERIOD",
                "history": [{"year": invalid_period, "value": 12.0}],
            }
            with self.subTest(period=invalid_period):
                self.assertIsNone(
                    _merge_valid_statistics_series(
                        None, incoming, "2026-11-28T23:00:00Z"
                    )
                )

    def test_generic_merge_drops_legacy_history_with_invalid_period_types(self):
        existing = {
            "indicator_code": "GENERIC_PERIOD_SANITIZATION",
            "history": [
                {"year": "2024", "value": 10.0},
                {"year": True, "value": 11.0},
                {"year": ["2025"], "value": 12.0},
                {"year": {"year": "2025"}, "value": 13.0},
            ],
        }
        incoming = {
            "indicator_code": "GENERIC_PERIOD_SANITIZATION",
            "history": [{"year": "2026", "value": 14.0}],
        }

        merged = _merge_statistics_series(
            existing, incoming, "2026-11-28T23:00:00Z"
        )

        self.assertEqual(
            [(point["year"], point["value"]) for point in merged["history"]],
            [("2024", 10.0), ("2026", 14.0)],
        )

    def test_generic_series_rejects_malformed_history_container(self):
        incoming = {
            "indicator_code": "GENERIC_TEST_INDICATOR",
            "history": "2024:12.0",
        }
        self.assertIsNone(
            _merge_valid_statistics_series(
                None, incoming, "2026-11-28T12:00:00Z"
            )
        )

    def test_carried_forward_series_is_sanitized_without_faking_a_new_collection(self):
        previous = {
            "indicator_code": "GENERIC_TEST_INDICATOR",
            "history": [
                {"year": "2022", "value": 12.0},
                {"year": "2023", "value": True},
                {"year": "2024", "value": None, "quality_flag": "not_available"},
                {"year": "2025", "value": float("inf")},
            ],
            "last_successful_collection_at": "2026-11-20T00:00:00Z",
            "collection_status": "collected",
        }

        carried = _carry_forward_statistics_series(
            previous, "2026-11-28T12:00:00Z"
        )

        self.assertEqual(
            [(point["year"], point["value"]) for point in carried["history"]],
            [("2022", 12.0), ("2024", None)],
        )
        self.assertEqual(carried["collection_status"], "carried_forward")
        self.assertEqual(
            carried["last_successful_collection_at"], "2026-11-20T00:00:00Z"
        )

    def test_regional_merge_rebuilds_previous_from_merged_chronological_history(self):
        existing = {
            "series_key": "HCP_TEST:all:MAR",
            "history": [
                {"year": "2022", "value": 2.0},
                {"year": "2024", "value": 4.0},
            ],
            "previous": {"year": "2022", "value": 2.0},
            "latest": {"year": "2024", "value": 4.0},
        }
        incoming = {
            "series_key": "HCP_TEST:all:MAR",
            "history": [{"year": "2023", "value": 3.0}],
            # This stale pointer must not override the merged history.
            "previous": {"year": "2021", "value": 1.0},
        }

        merged = _merge_regional_statistics_series(
            existing, incoming, "2026-11-28T17:00:00Z"
        )

        self.assertEqual(
            [(point["year"], point["value"]) for point in merged["history"]],
            [("2022", 2.0), ("2023", 3.0), ("2024", 4.0)],
        )
        self.assertEqual(merged["latest"], {"year": "2024", "value": 4.0})
        self.assertEqual(merged["previous"], {"year": "2023", "value": 3.0})

    def test_regional_previous_point_does_not_skip_an_explicit_missing_period(self):
        self.assertIsNone(
            _regional_previous_numeric_point({"year": "2025-T2", "value": None})
        )
        self.assertIsNone(
            _regional_previous_numeric_point({"year": "2025-T2", "value": True})
        )
        self.assertEqual(
            _regional_previous_numeric_point({"year": "2025-T2", "value": 12.5}),
            {"year": "2025-T2", "value": 12.5},
        )

    def test_regional_merge_preserves_known_metadata_when_incoming_fields_are_blank(self):
        existing = {
            "series_key": "HCP_TEST:all:MAR",
            "unit_fr": "%",
            "unit_ar": "٪",
            "frequency": "quarterly",
            "geography_level": "region",
            "geography_code": "MAR",
            "residence_scope": "all",
            "comparability_group": "HCP_TEST_2026",
            "history": [{"year": "2025-T1", "value": 10.0}],
        }
        incoming = {
            "series_key": "HCP_TEST:all:MAR",
            "unit_fr": "",
            "unit_ar": "",
            "frequency": "",
            "geography_level": "",
            "geography_code": "",
            "residence_scope": "",
            "comparability_group": "",
            "history": [{"year": "2025-T2", "value": 11.0}],
        }

        merged = _merge_regional_statistics_series(
            existing, incoming, "2026-11-28T19:00:00Z"
        )

        for field in (
            "unit_fr",
            "unit_ar",
            "frequency",
            "geography_level",
            "geography_code",
            "residence_scope",
            "comparability_group",
        ):
            with self.subTest(field=field):
                self.assertEqual(merged[field], existing[field])
        self.assertEqual(
            [(point["year"], point["value"]) for point in merged["history"]],
            [("2025-T1", 10.0), ("2025-T2", 11.0)],
        )

    def test_regional_merge_refuses_to_mix_different_units(self):
        existing = {
            "series_key": "HCP_TEST:all:MAR",
            "unit_fr": "%",
            "frequency": "quarterly",
            "geography_code": "MAR",
            "residence_scope": "all",
            "history": [{"year": "2024", "value": 10.0}],
        }
        incoming = {
            "series_key": "HCP_TEST:all:MAR",
            "unit_fr": "milliers de personnes",
            "frequency": "quarterly",
            "geography_code": "MAR",
            "residence_scope": "all",
            "history": [{"year": "2025", "value": 12.0}],
        }
        self.assertIsNone(
            _merge_regional_statistics_series(
                existing, incoming, "2026-11-28T18:00:00Z"
            )
        )

    def test_regional_merge_refuses_to_mix_different_frequencies(self):
        existing = {
            "series_key": "HCP_TEST:all:MAR",
            "unit_fr": "%",
            "frequency": "annual",
            "geography_code": "MAR",
            "residence_scope": "all",
            "history": [{"year": "2024", "value": 10.0}],
        }
        incoming = {
            "series_key": "HCP_TEST:all:MAR",
            "unit_fr": "%",
            "frequency": "quarterly",
            "geography_code": "MAR",
            "residence_scope": "all",
            "history": [{"year": "2025-T1", "value": 12.0}],
        }
        self.assertIsNone(
            _merge_regional_statistics_series(
                existing, incoming, "2026-11-28T18:00:00Z"
            )
        )

    def test_regional_merge_rejects_non_object_observation_rows(self):
        incoming = {
            "series_key": "HCP_TEST:all:MAR",
            "history": [
                {"year": "2024", "value": 12.0},
                ["2025", 13.0],
            ],
        }
        self.assertIsNone(
            _merge_regional_statistics_series(
                None, incoming, "2026-11-28T17:00:00Z"
            )
        )

    def test_regional_collection_rejects_all_missing_or_malformed_periods(self):
        all_missing = {
            "series_key": "HCP_TEST:all:MAR",
            "history": [
                {"year": "2024", "value": None},
                {"year": "2025", "value": None},
            ],
        }
        malformed_period = {
            "series_key": "HCP_TEST:all:MAR",
            "history": [{"year": ["2025"], "value": 12.0}],
        }

        self.assertIsNone(
            _merge_regional_statistics_series(
                None, all_missing, "2026-11-28T16:00:00Z"
            )
        )
        self.assertIsNone(
            _merge_regional_statistics_series(
                None, malformed_period, "2026-11-28T16:00:00Z"
            )
        )

    def test_regional_collection_rejects_boolean_observations(self):
        incoming = {
            "series_key": "HCP_TEST:all:MAR",
            "history": [
                {"year": "2024", "value": 12.0},
                {"year": "2025", "value": True},
            ],
        }
        self.assertIsNone(
            _merge_regional_statistics_series(
                None, incoming, "2026-11-28T16:00:00Z"
            )
        )

    def test_regional_carried_forward_series_sanitizes_history_and_preserves_collection_date(self):
        previous = {
            "series_key": "HCP_TEST:all:MAR",
            "indicator_code": "HCP_TEST",
            "history": [
                {"year": "2022", "value": 12.0},
                {"year": "2023", "value": True},
                {"year": "2024", "value": None, "quality_flag": "not_available"},
                {"year": "2025", "value": float("inf")},
                {"year": ["2026"], "value": 99.0},
            ],
            "latest": {"year": "2025", "value": float("nan")},
            "previous": {"year": "2024", "value": None},
            "last_successful_collection_at": "2026-11-20T00:00:00Z",
            "collection_status": "collected",
        }

        carried = _carry_forward_regional_statistics_series(
            previous, "2026-11-28T16:00:00Z"
        )

        self.assertEqual(
            [(point["year"], point["value"]) for point in carried["history"]],
            [("2022", 12.0), ("2024", None)],
        )
        self.assertEqual(carried["latest"]["year"], "2024")
        self.assertIsNone(carried["latest"]["value"])
        self.assertEqual(carried["previous"]["year"], "2022")
        self.assertEqual(carried["collection_status"], "carried_forward")
        self.assertEqual(
            carried["last_successful_collection_at"], "2026-11-20T00:00:00Z"
        )

    def test_regional_carried_forward_series_is_dropped_without_numeric_observations(self):
        previous = {
            "series_key": "HCP_TEST:all:MAR",
            "history": [
                {"year": "2024", "value": None},
                {"year": "2025", "value": False},
                {"year": "2026", "value": "12.5"},
            ],
        }
        self.assertIsNone(
            _carry_forward_regional_statistics_series(
                previous, "2026-11-28T16:00:00Z"
            )
        )

    def test_new_series_is_initialized_without_existing_history(self):
        incoming = {
            "indicator_code": "NEW_INDICATOR",
            "history": [{"year": "2026", "value": 5}],
            "latest": {"year": "2026", "value": 5},
        }

        merged = _merge_statistics_series(None, incoming, "2026-11-27T04:00:00Z")

        self.assertEqual(merged["history"], incoming["history"])
        self.assertEqual(merged["collection_status"], "collected")
        self.assertEqual(merged["last_successful_collection_at"], "2026-11-27T04:00:00Z")


if __name__ == "__main__":
    unittest.main()
