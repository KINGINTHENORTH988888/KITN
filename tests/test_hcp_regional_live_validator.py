import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import validate_hcp_emo_regional_live as validator


class HcpRegionalLiveValidatorTests(unittest.TestCase):
    @staticmethod
    def _complete_live_items():
        regions = [f"REGION_{index:02d}" for index in range(12)] + ["DAKHLA_OUED_ED_DAHAB"]
        scopes = ("all", "urban", "rural")
        indicators = [
            "HCP_EMO_REGIONAL_STRICT_UNEMPLOYMENT",
            "INDICATOR_2",
            "INDICATOR_3",
            "INDICATOR_4",
            "INDICATOR_5",
            "INDICATOR_6",
        ]
        items = []
        for indicator in indicators:
            for scope in scopes:
                for region in regions:
                    history = [
                        {"year": period, "value": 10.0, "quality_flag": "standard"}
                        for period in ("T1/2026", "T2/2026", "T3/2026")
                    ]
                    series = {
                        "indicator_code": indicator,
                        "residence_scope": scope,
                        "geography_code": region,
                        "history": history,
                        "latest": dict(history[-1]),
                    }
                    items.append({"regional_statistics": [series]})
        return items

    def test_default_live_validation_does_not_write_repository_data(self):
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=self._complete_live_items()),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            validator.main()

        write_dataset.assert_not_called()

    def test_duplicate_region_indicator_scope_row_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[-1] = items[0]
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "exactly one row"):
                validator.main(write_output=True)

        write_dataset.assert_not_called()

    def test_main_writes_only_when_write_output_is_true(self):
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=self._complete_live_items()),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            validator.main(write_output=True)

        write_dataset.assert_called_once()
        payload, paths = write_dataset.call_args.args
        self.assertEqual(payload["series_count"], 234)
        self.assertEqual(
            [path.as_posix() for path in paths],
            [
                "data/regional-statistics.json",
                "public/data/regional-statistics.json",
            ],
        )

    def test_non_object_collector_result_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[0] = ["malformed"]
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "result\\[0\\] must be an object"):
                validator.main(write_output=True)

        write_dataset.assert_not_called()

    def test_non_string_collection_warning_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[0]["statistics_collection_warnings"] = [{"warning": "bad"}]
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "must be a non-empty string"):
                validator.main(write_output=True)

        write_dataset.assert_not_called()

    def test_unhashable_dimension_is_rejected_cleanly_before_writing(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["residence_scope"] = ["all"]
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "residence_scope must be a non-empty string"):
                validator.main(write_output=True)

        write_dataset.assert_not_called()

    def test_malformed_history_point_is_rejected_cleanly_before_writing(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["history"][0] = "not-an-observation"
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "history\\[0\\] must be an object"):
                validator.main(write_output=True)

        write_dataset.assert_not_called()

    def test_non_numeric_observation_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["history"][0]["value"] = "10.5"
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "finite number or null"):
                validator.main(write_output=True)
        write_dataset.assert_not_called()

    def test_boolean_or_non_finite_observation_is_rejected_before_writing(self):
        for invalid_value in (True, float("nan"), float("inf")):
            with self.subTest(value=invalid_value):
                items = self._complete_live_items()
                items[0]["regional_statistics"][0]["history"][0]["value"] = invalid_value
                with (
                    patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
                    patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
                    patch.object(validator, "_write_regional_dataset") as write_dataset,
                ):
                    with self.assertRaisesRegex(SystemExit, "finite number or null"):
                        validator.main(write_output=True)
                write_dataset.assert_not_called()

    def test_extremely_large_integer_is_rejected_without_overflow(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["history"][0]["value"] = 10 ** 10000
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "finite number or null"):
                validator.main(write_output=True)
        write_dataset.assert_not_called()

    def test_malformed_quarter_label_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["history"][0]["year"] = "2026-Q1"
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "invalid quarter"):
                validator.main(write_output=True)
        write_dataset.assert_not_called()

    def test_duplicate_or_out_of_order_history_periods_are_rejected(self):
        for history in (
            [
                {"year": "T1/2026", "value": 10.0, "quality_flag": "standard"},
                {"year": "T1/2026", "value": 11.0, "quality_flag": "standard"},
                {"year": "T3/2026", "value": 12.0, "quality_flag": "standard"},
            ],
            [
                {"year": "T2/2026", "value": 10.0, "quality_flag": "standard"},
                {"year": "T1/2026", "value": 11.0, "quality_flag": "standard"},
                {"year": "T3/2026", "value": 12.0, "quality_flag": "standard"},
            ],
        ):
            with self.subTest(history=history):
                items = self._complete_live_items()
                items[0]["regional_statistics"][0]["history"] = history
                items[0]["regional_statistics"][0]["latest"] = history[-1]
                with (
                    patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
                    patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
                    patch.object(validator, "_write_regional_dataset") as write_dataset,
                ):
                    with self.assertRaisesRegex(SystemExit, "unique and chronological"):
                        validator.main(write_output=True)
                write_dataset.assert_not_called()

    def test_unhashable_quality_flag_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["history"][0]["quality_flag"] = ["standard"]
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "quality_flag is invalid"):
                validator.main(write_output=True)
        write_dataset.assert_not_called()

    def test_invalid_quality_flag_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["history"][0]["quality_flag"] = "estimated"
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "quality_flag is invalid"):
                validator.main(write_output=True)
        write_dataset.assert_not_called()

    def test_stale_latest_pointer_is_rejected_before_writing(self):
        items = self._complete_live_items()
        items[0]["regional_statistics"][0]["latest"] = {"year": "T2/2026", "value": 10.0}
        with (
            patch.object(Path, "read_text", return_value='[{"id":"hcp_labour_statistics"}]'),
            patch.object(validator, "collect_hcp_labour_statistics", return_value=items),
            patch.object(validator, "_write_regional_dataset") as write_dataset,
        ):
            with self.assertRaisesRegex(SystemExit, "latest must match"):
                validator.main(write_output=True)

        write_dataset.assert_not_called()

    def test_explicit_dataset_writer_keeps_source_and_public_mirror_identical(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            first = Path(temporary_directory) / "data" / "regional-statistics.json"
            second = Path(temporary_directory) / "public" / "data" / "regional-statistics.json"
            payload = {"series_count": 234, "series": [{"indicator_code": "TEST"}]}
            validator._write_regional_dataset(payload, (first, second))

            self.assertTrue(first.is_file())
            self.assertTrue(second.is_file())
            self.assertEqual(json.loads(first.read_text(encoding="utf-8"))["series_count"], 234)
            self.assertEqual(first.read_bytes(), second.read_bytes())


if __name__ == "__main__":
    unittest.main()
