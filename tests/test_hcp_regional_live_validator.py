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
                    series = {
                        "indicator_code": indicator,
                        "residence_scope": scope,
                        "geography_code": region,
                        "history": [
                            {"year": period, "value": 10.0}
                            for period in ("T1/2026", "T2/2026", "T3/2026")
                        ],
                        "latest": {"year": "T3/2026", "value": 10.0},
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
