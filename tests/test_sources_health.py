import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone

from scripts.validate_sources_health import compare_source_health


class TestSourceHealthCoverage(unittest.TestCase):
    def test_strict_health_gate_runs_after_pipeline_before_generated_data_is_committed(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github" / "workflows" / "main.yml").read_text(encoding="utf-8")
        gate_name = "Enforce complete and fresh source health report (final gate)"
        self.assertEqual(workflow.count(gate_name), 1)

        collection_start = workflow.index("\n  collect-and-update:")
        pipeline_step = workflow.index("- name: Run KITN pipeline", collection_start)
        gate_step = workflow.index(gate_name, collection_start)
        commit_step = workflow.index("- name: Commit and push generated data only", collection_start)

        self.assertLess(pipeline_step, gate_step)
        self.assertLess(gate_step, commit_step)
        self.assertNotIn(gate_name, workflow[:collection_start])
        self.assertIn(
            "run: PYTHONPATH=. python scripts/validate_sources_health.py --strict",
            workflow[gate_step:commit_step],
        )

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

    def test_pending_initial_collection_sources_are_not_misreported_as_missing(self):
        sources = [
            {"id": "already-tracked", "enabled": True},
            {"id": "new-feed", "enabled": True, "requires_initial_collection": True},
        ]
        report = {"active_sources": 1, "sources": [{"source_id": "already-tracked"}]}
        result = compare_source_health(sources, report)
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(result["active_total"], 1)
        self.assertEqual(result["enabled_total"], 2)
        self.assertEqual(result["pending_initial_collection_ids"], ["new-feed"])
        self.assertEqual(result["missing_source_ids"], [])

    def test_pending_source_becomes_health_tracked_after_first_collection(self):
        sources = [
            {"id": "already-tracked", "enabled": True},
            {"id": "new-feed", "enabled": True, "requires_initial_collection": True},
        ]
        report = {
            "active_sources": 2,
            "sources": [{"source_id": "already-tracked"}, {"source_id": "new-feed"}],
        }
        result = compare_source_health(sources, report)
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(result["active_total"], 2)
        self.assertEqual(result["pending_initial_collection_ids"], [])
        self.assertEqual(result["missing_source_ids"], [])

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

    def test_rejects_non_object_source_configuration_rows(self):
        result = compare_source_health(
            [{"id": "a"}, "not-an-object"],
            {"sources": [{"source_id": "a"}]},
        )
        self.assertEqual(result["non_object_source_rows"], [1])
        self.assertFalse(result["coverage_complete"])

    def test_rejects_non_boolean_enabled_flags(self):
        result = compare_source_health(
            [{"id": "a", "enabled": "false"}],
            {"active_sources": 1, "sources": [{"source_id": "a"}]},
        )
        self.assertEqual(result["invalid_enabled_flags"], [0])
        self.assertFalse(result["coverage_complete"])

    def test_rejects_boolean_declared_active_count(self):
        result = compare_source_health(
            [{"id": "a"}],
            {"active_sources": True, "sources": [{"source_id": "a"}]},
        )
        self.assertFalse(result["declared_count_is_valid"])
        self.assertFalse(result["declared_count_matches"])

    def test_rejects_active_source_without_id(self):
        result = compare_source_health([{"enabled": True}], {"sources": []})
        self.assertEqual(result["active_rows_without_id"], [0])
        self.assertFalse(result["coverage_complete"])

    def test_rejects_inconsistent_declared_active_count(self):
        result = compare_source_health([{"id": "a"}], {"active_sources": 2, "sources": [{"source_id": "a"}]})
        self.assertFalse(result["declared_count_matches"])
        self.assertFalse(result["coverage_complete"])

    def test_declared_active_count_matches_report_rows_not_configured_sources(self):
        result = compare_source_health(
            [
                {"id": "a", "enabled": True},
                {"id": "b", "enabled": True},
                {"id": "off", "enabled": False},
            ],
            {"active_sources": 1, "sources": [{"source_id": "a"}]},
        )
        self.assertTrue(result["declared_count_matches"])
        self.assertEqual(result["missing_source_ids"], ["b"])
        self.assertFalse(result["coverage_complete"])

    def test_rejects_report_count_that_matches_config_but_not_health_rows(self):
        result = compare_source_health(
            [{"id": "a", "enabled": True}, {"id": "b", "enabled": True}],
            {"active_sources": 2, "sources": [{"source_id": "a"}]},
        )
        self.assertFalse(result["declared_count_matches"])
        self.assertEqual(result["missing_source_ids"], ["b"])

    def test_rejects_non_list_health_rows(self):
        result = compare_source_health([{"id": "a"}], {"sources": {"source_id": "a"}})
        self.assertFalse(result["health_rows_is_list"])
        self.assertFalse(result["coverage_complete"])

    def test_rejects_health_rows_without_source_id(self):
        result = compare_source_health([{"id": "a"}], {"sources": [{"status": "ok"}]})
        self.assertEqual(result["health_rows_without_id"], [0])
        self.assertFalse(result["coverage_complete"])

    def test_marks_future_timestamp_as_invalid(self):
        now = datetime(2026, 11, 28, tzinfo=timezone.utc)
        result = compare_source_health(
            [{"id": "a"}],
            {"updated_at": "2026-11-29T00:00:00Z", "sources": [{"source_id": "a"}]},
            now=now,
        )
        self.assertEqual(result["freshness_status"], "invalid_future_timestamp")

    def test_small_future_clock_skew_matches_frontend_five_minute_tolerance(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        result = compare_source_health(
            [{"id": "a"}],
            {
                "updated_at": "2026-11-29T12:04:00Z",
                "sources": [{"source_id": "a", "status": "ok", "checked_at": "2026-11-29T12:04:00Z"}],
            },
            now=now,
        )
        self.assertEqual(result["freshness_status"], "fresh")
        self.assertEqual(result["report_age_hours"], 0.0)
        self.assertTrue(result["diagnostics_complete"])
        self.assertEqual(result["invalid_health_row_timestamps"], [])

    def test_future_clock_skew_beyond_five_minutes_is_rejected(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        result = compare_source_health(
            [{"id": "a"}],
            {
                "updated_at": "2026-11-29T12:06:00Z",
                "sources": [{"source_id": "a", "status": "ok", "checked_at": "2026-11-29T12:06:00Z"}],
            },
            now=now,
        )
        self.assertEqual(result["freshness_status"], "invalid_future_timestamp")
        self.assertEqual(result["invalid_health_row_timestamps"], ["0.future"])
        self.assertFalse(result["diagnostics_complete"])
    def test_marks_old_health_snapshot_as_stale(self):
        result = compare_source_health(
            [{"id": "a"}],
            {"active_sources": 1, "updated_at": "2026-11-26T00:00:00Z", "sources": [{"source_id": "a"}]},
            now=datetime(2026, 11, 28, tzinfo=timezone.utc),
        )
        self.assertEqual(result["freshness_status"], "stale")
        self.assertEqual(result["report_age_hours"], 48.0)

    def test_marks_missing_or_invalid_timestamp_as_unknown_or_invalid(self):
        now = datetime(2026, 11, 28, tzinfo=timezone.utc)
        missing = compare_source_health([{"id": "a"}], {"sources": [{"source_id": "a"}]}, now=now)
        invalid = compare_source_health([{"id": "a"}], {"updated_at": "not-a-date", "sources": [{"source_id": "a"}]}, now=now)
        self.assertEqual(missing["freshness_status"], "unknown")
        self.assertEqual(invalid["freshness_status"], "invalid_timestamp")

    def test_rejects_invalid_report_totals_and_row_counts(self):
        result = compare_source_health(
            [{"id": "a"}],
            {
                "active_sources": 1,
                "total_fetched": True,
                "total_accepted": 3,
                "sources": [{"source_id": "a", "fetched": 2, "accepted": 3}],
            },
        )
        self.assertEqual(result["invalid_report_count_fields"], ["total_fetched"])
        self.assertEqual(
            result["invalid_health_row_count_fields"],
            ["0.accepted_exceeds_fetched"],
        )

    def test_detects_report_aggregate_count_mismatch(self):
        result = compare_source_health(
            [{"id": "a"}],
            {
                "active_sources": 1,
                "total_fetched": 9,
                "total_accepted": 2,
                "sources": [{"source_id": "a", "fetched": 8, "accepted": 2}],
            },
        )
        self.assertEqual(result["aggregate_count_mismatches"], ["total_fetched"])

    def test_public_health_snapshot_is_an_exact_mirror_of_internal_snapshot(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        internal = (root / "data" / "sources-health.json").read_bytes()
        public = (root / "public" / "data" / "sources-health.json").read_bytes()

        self.assertEqual(public, internal)

    def test_repository_snapshot_declared_count_matches_report_rows(self):
        import json
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        sources = json.loads((root / "data" / "sources.json").read_text(encoding="utf-8"))
        report = json.loads((root / "data" / "sources-health.json").read_text(encoding="utf-8"))
        # This repository fixture is a point-in-time snapshot. Evaluate its
        # per-source diagnostics at the snapshot timestamp so this structural
        # integrity test remains deterministic; live freshness is checked by
        # the dedicated validator in CI.
        snapshot_time = datetime.fromisoformat(report["updated_at"].replace("Z", "+00:00"))
        result = compare_source_health(sources, report, now=snapshot_time)

        self.assertEqual(report["active_sources"], 21)
        self.assertEqual(report["active_sources"], len(report["sources"]))
        self.assertTrue(result["declared_count_matches"])
        self.assertEqual(result["missing_source_ids"], [])
        self.assertEqual(result["unexpected_source_ids"], [])
        self.assertTrue(result["coverage_complete"])
        self.assertTrue(result["diagnostics_complete"])
        self.assertEqual(
            report["total_fetched"],
            sum(row["fetched"] for row in report["sources"]),
        )
        self.assertEqual(
            report["total_accepted"],
            sum(row["accepted"] for row in report["sources"]),
        )

    def test_rejects_non_string_source_identifiers(self):
        result = compare_source_health(
            [{"id": 123}],
            {"sources": [{"source_id": ["a"]}]},
        )
        self.assertEqual(result["active_rows_without_id"], [0])
        self.assertEqual(result["health_rows_without_id"], [0])
        self.assertFalse(result["coverage_complete"])

    def test_requires_row_counts_when_aggregate_totals_are_declared(self):
        result = compare_source_health(
            [{"id": "a"}, {"id": "b"}],
            {
                "total_fetched": 4,
                "total_accepted": 2,
                "sources": [
                    {"source_id": "a", "fetched": 2, "accepted": 1},
                    {"source_id": "b", "accepted": 1},
                ],
            },
        )
        self.assertEqual(result["invalid_health_row_count_fields"], ["1.fetched_missing"])
        self.assertFalse(result["coverage_complete"])

    def test_coverage_is_false_when_aggregate_counters_are_inconsistent(self):
        result = compare_source_health(
            [{"id": "a"}],
            {
                "total_fetched": 9,
                "total_accepted": 2,
                "sources": [{"source_id": "a", "fetched": 8, "accepted": 2}],
            },
        )
        self.assertEqual(result["aggregate_count_mismatches"], ["total_fetched"])
        self.assertFalse(result["coverage_complete"])

    def test_strict_cli_fails_when_enabled_source_is_missing(self):
        from scripts import validate_sources_health

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources_path = root / "sources.json"
            health_path = root / "sources-health.json"
            sources_path.write_text(json.dumps([{"id": "a"}, {"id": "b"}]), encoding="utf-8")
            health_path.write_text(
                json.dumps({
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                    "active_sources": 1,
                    "total_fetched": 0,
                    "total_accepted": 0,
                    "sources": [{"source_id": "a", "fetched": 0, "accepted": 0}],
                }),
                encoding="utf-8",
            )
            with patch.object(validate_sources_health, "SOURCES_FILE", sources_path), \
                 patch.object(validate_sources_health, "HEALTH_FILE", health_path), \
                 patch.object(sys, "argv", ["validate_sources_health.py", "--strict"]):
                self.assertEqual(validate_sources_health.main(), 1)

    def test_strict_cli_fails_when_report_is_stale(self):
        from scripts import validate_sources_health

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources_path = root / "sources.json"
            health_path = root / "sources-health.json"
            sources_path.write_text(json.dumps([{"id": "a"}]), encoding="utf-8")
            health_path.write_text(
                json.dumps({
                    "updated_at": "2020-01-01T00:00:00Z",
                    "active_sources": 1,
                    "total_fetched": 0,
                    "total_accepted": 0,
                    "sources": [{
                        "source_id": "a", "status": "ok",
                        "checked_at": "2020-01-01T00:00:00Z",
                        "fetched": 0, "accepted": 0,
                    }],
                }),
                encoding="utf-8",
            )
            with patch.object(validate_sources_health, "SOURCES_FILE", sources_path), \
                 patch.object(validate_sources_health, "HEALTH_FILE", health_path), \
                 patch.object(sys, "argv", ["validate_sources_health.py", "--strict"]):
                self.assertEqual(validate_sources_health.main(), 1)

    def test_non_strict_cli_warns_but_accepts_stale_report(self):
        from scripts import validate_sources_health

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources_path = root / "sources.json"
            health_path = root / "sources-health.json"
            sources_path.write_text(json.dumps([{"id": "a"}]), encoding="utf-8")
            health_path.write_text(
                json.dumps({
                    "updated_at": "2020-01-01T00:00:00Z",
                    "active_sources": 1,
                    "total_fetched": 0,
                    "total_accepted": 0,
                    "sources": [{
                        "source_id": "a", "status": "ok",
                        "checked_at": "2020-01-01T00:00:00Z",
                        "fetched": 0, "accepted": 0,
                    }],
                }),
                encoding="utf-8",
            )
            with patch.object(validate_sources_health, "SOURCES_FILE", sources_path), \
                 patch.object(validate_sources_health, "HEALTH_FILE", health_path), \
                 patch.object(sys, "argv", ["validate_sources_health.py"]), \
                 patch("builtins.print") as mocked_print:
                self.assertEqual(validate_sources_health.main(), 0)
            printed = " ".join(str(arg) for call in mocked_print.call_args_list for arg in call.args)
            self.assertIn("SOURCE HEALTH WARNING", printed)
            self.assertNotIn("SOURCE HEALTH OK", printed)

    def test_strict_cli_accepts_complete_fresh_report(self):
        from scripts import validate_sources_health

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources_path = root / "sources.json"
            health_path = root / "sources-health.json"
            sources_path.write_text(json.dumps([{"id": "a"}]), encoding="utf-8")
            health_path.write_text(
                json.dumps({
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                    "active_sources": 1,
                    "total_fetched": 0,
                    "total_accepted": 0,
                    "sources": [{"source_id": "a", "status": "ok", "checked_at": datetime.now(timezone.utc).isoformat(), "fetched": 0, "accepted": 0}],
                }),
                encoding="utf-8",
            )
            with patch.object(validate_sources_health, "SOURCES_FILE", sources_path), \
                 patch.object(validate_sources_health, "HEALTH_FILE", health_path), \
                 patch.object(sys, "argv", ["validate_sources_health.py", "--strict"]):
                self.assertEqual(validate_sources_health.main(), 0)

    def test_accepts_complete_one_to_one_coverage(self):
        result = compare_source_health(
            [{"id": "a"}, {"id": "b"}],
            {"active_sources": 2, "sources": [{"source_id": "a"}, {"source_id": "b"}]},
        )
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(result["missing_source_ids"], [])
    def test_rejects_date_only_health_timestamp(self):
        result = compare_source_health(
            [{"id": "a"}],
            {"updated_at": "2026-11-28", "sources": [{"source_id": "a"}]},
            now=datetime(2026, 11, 28, tzinfo=timezone.utc),
        )
        self.assertEqual(result["freshness_status"], "invalid_timestamp")
        self.assertIsNone(result["report_age_hours"])

    def test_rejects_timezone_naive_health_timestamp(self):
        result = compare_source_health(
            [{"id": "a"}],
            {"updated_at": "2026-11-28T10:00:00", "sources": [{"source_id": "a"}]},
            now=datetime(2026, 11, 28, 12, tzinfo=timezone.utc),
        )
        self.assertEqual(result["freshness_status"], "invalid_timestamp")
        self.assertIsNone(result["report_age_hours"])

    def test_accepts_explicit_offset_health_timestamp(self):
        result = compare_source_health(
            [{"id": "a"}],
            {"updated_at": "2026-11-27T18:00:00+02:00", "sources": [{"source_id": "a"}]},
            now=datetime(2026, 11, 27, 17, tzinfo=timezone.utc),
        )
        self.assertEqual(result["freshness_status"], "fresh")
        self.assertEqual(result["report_age_hours"], 1.0)


    def test_rejects_impossible_calendar_date_and_timezone_offset(self):
        now = datetime(2026, 11, 28, tzinfo=timezone.utc)
        invalid_date = compare_source_health(
            [{"id": "a"}],
            {"updated_at": "2026-13-28T10:00:00Z", "sources": [{"source_id": "a"}]},
            now=now,
        )
        invalid_offset = compare_source_health(
            [{"id": "a"}],
            {"updated_at": "2026-11-28T10:00:00+25:00", "sources": [{"source_id": "a"}]},
            now=now,
        )
        excessive_offset = compare_source_health(
            [{"id": "a"}],
            {"updated_at": "2026-11-28T10:00:00+14:30", "sources": [{"source_id": "a"}]},
            now=now,
        )
        self.assertEqual(invalid_date["freshness_status"], "invalid_timestamp")
        self.assertEqual(invalid_offset["freshness_status"], "invalid_timestamp")
        self.assertEqual(excessive_offset["freshness_status"], "invalid_timestamp")


    def test_rejects_invalid_freshness_thresholds(self):
        for threshold in (float("nan"), float("inf"), float("-inf"), -1, True, "24", 10**1000):
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    compare_source_health([], {"sources": []}, max_age_hours=threshold)

    def test_rejects_naive_or_non_datetime_reference_clock(self):
        with self.assertRaises(ValueError):
            compare_source_health(
                [], {"sources": []}, now=datetime(2026, 11, 28, 12)
            )
        with self.assertRaises(TypeError):
            compare_source_health([], {"sources": []}, now="2026-11-28T12:00:00Z")

    def test_coverage_gate_accepts_error_and_warning_statuses_when_all_sources_are_reported(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        result = compare_source_health(
            [{"id": "rss_source"}, {"id": "pdf_source"}, {"id": "healthy_source"}],
            {
                "updated_at": "2026-11-29T11:30:00Z",
                "active_sources": 3,
                "total_fetched": 2,
                "total_accepted": 1,
                "sources": [
                    {"source_id": "rss_source", "status": "error", "checked_at": "2026-11-29T11:30:00Z", "fetched": 0, "accepted": 0},
                    {"source_id": "pdf_source", "status": "warning", "checked_at": "2026-11-29T11:30:00Z", "fetched": 1, "accepted": 0},
                    {"source_id": "healthy_source", "status": "ok", "checked_at": "2026-11-29T11:30:00Z", "fetched": 1, "accepted": 1},
                ],
            },
            now=now,
        )
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(result["missing_source_ids"], [])
        self.assertEqual(result["freshness_status"], "fresh")
        self.assertTrue(result["diagnostics_complete"])

    def test_rejects_missing_or_unknown_health_row_status(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        missing = compare_source_health(
            [{"id": "a"}],
            {"sources": [{"source_id": "a", "checked_at": "2026-11-29T11:30:00Z"}]},
            now=now,
        )
        unknown = compare_source_health(
            [{"id": "a"}],
            {"sources": [{"source_id": "a", "status": "success", "checked_at": "2026-11-29T11:30:00Z"}]},
            now=now,
        )
        self.assertEqual(missing["invalid_health_row_statuses"], ["0"])
        self.assertEqual(unknown["invalid_health_row_statuses"], ["0"])
        # Missing status preserves legacy one-to-one ID coverage, but an
        # explicitly supplied invalid status makes the row untrustworthy.
        self.assertTrue(missing["coverage_complete"])
        self.assertFalse(unknown["coverage_complete"])
        self.assertFalse(missing["diagnostics_complete"])

    def test_distinguishes_stale_from_invalid_row_check_timestamps(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        cases = [
            ("", "invalid_health_row_timestamps", "0.missing_or_invalid"),
            ("2026-11-28T10:00:00Z", "stale_health_row_timestamps", "0.stale"),
            ("2026-11-29T13:00:00Z", "invalid_health_row_timestamps", "0.future"),
            ("2026-13-29T11:00:00Z", "invalid_health_row_timestamps", "0.invalid"),
        ]
        for checked_at, expected_field, expected in cases:
            with self.subTest(checked_at=checked_at):
                result = compare_source_health(
                    [{"id": "a"}],
                    {"sources": [{"source_id": "a", "status": "ok", "checked_at": checked_at}]},
                    now=now,
                )
                self.assertEqual(result[expected_field], [expected])
                self.assertFalse(result["diagnostics_complete"])

    def test_accepts_complete_recent_per_source_diagnostics(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        result = compare_source_health(
            [{"id": "a"}],
            {"sources": [{"source_id": "a", "status": "warning", "checked_at": "2026-11-29T11:30:00Z"}]},
            now=now,
        )
        self.assertTrue(result["diagnostics_complete"])
        self.assertEqual(result["invalid_health_row_statuses"], [])
        self.assertEqual(result["invalid_health_row_timestamps"], [])
        self.assertEqual(result["stale_health_row_timestamps"], [])

    def test_strict_cli_fails_when_per_source_diagnostic_is_missing(self):
        from scripts import validate_sources_health

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources_path = root / "sources.json"
            health_path = root / "sources-health.json"
            sources_path.write_text(json.dumps([{"id": "a"}]), encoding="utf-8")
            health_path.write_text(
                json.dumps({
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                    "active_sources": 1,
                    "total_fetched": 0,
                    "total_accepted": 0,
                    "sources": [{
                        "source_id": "a",
                        "status": "ok",
                        "fetched": 0,
                        "accepted": 0,
                    }],
                }),
                encoding="utf-8",
            )
            with patch.object(validate_sources_health, "SOURCES_FILE", sources_path), \
                 patch.object(validate_sources_health, "HEALTH_FILE", health_path), \
                 patch.object(sys, "argv", ["validate_sources_health.py", "--strict"]):
                self.assertEqual(validate_sources_health.main(), 1)


    def test_rejects_unhashable_health_status_values_without_crashing(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        for invalid_status in ([], {}, ["ok"], {"status": "ok"}):
            with self.subTest(status=invalid_status):
                result = compare_source_health(
                    [{"id": "a"}],
                    {
                        "updated_at": "2026-11-29T11:00:00Z",
                        "active_sources": 1,
                        "sources": [{
                            "source_id": "a",
                            "status": invalid_status,
                            "checked_at": "2026-11-29T11:00:00Z",
                        }],
                    },
                    now=now,
                )
                self.assertEqual(result["invalid_health_row_statuses"], ["0"])
                self.assertFalse(result["diagnostics_complete"])
                self.assertFalse(result["coverage_complete"])


    def test_health_status_counts_distinguish_complete_diagnostics_from_source_success(self):
        now = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
        result = compare_source_health(
            [{"id": "ok"}, {"id": "warning"}, {"id": "error"}],
            {
                "updated_at": "2026-11-29T11:30:00Z",
                "active_sources": 3,
                "total_fetched": 1,
                "total_accepted": 1,
                "sources": [
                    {"source_id": "ok", "status": "ok", "checked_at": "2026-11-29T11:30:00Z", "fetched": 1, "accepted": 1},
                    {"source_id": "warning", "status": "warning", "checked_at": "2026-11-29T11:30:00Z", "fetched": 0, "accepted": 0},
                    {"source_id": "error", "status": "error", "checked_at": "2026-11-29T11:30:00Z", "fetched": 0, "accepted": 0},
                ],
            },
            now=now,
        )
        self.assertTrue(result["coverage_complete"])
        self.assertTrue(result["diagnostics_complete"])
        self.assertEqual(result["health_status_counts"], {"ok": 1, "warning": 1, "error": 1})

    def test_strict_cli_reports_complete_diagnostics_without_claiming_failed_sources_are_healthy(self):
        from scripts import validate_sources_health

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources_path = root / "sources.json"
            health_path = root / "sources-health.json"
            checked_at = datetime.now(timezone.utc).isoformat()
            sources_path.write_text(
                json.dumps([{"id": "healthy"}, {"id": "unavailable"}]),
                encoding="utf-8",
            )
            health_path.write_text(
                json.dumps({
                    "updated_at": checked_at,
                    "active_sources": 2,
                    "total_fetched": 1,
                    "total_accepted": 1,
                    "sources": [
                        {"source_id": "healthy", "status": "ok", "checked_at": checked_at, "fetched": 1, "accepted": 1},
                        {"source_id": "unavailable", "status": "error", "error": "HTTP 403", "checked_at": checked_at, "fetched": 0, "accepted": 0},
                    ],
                }),
                encoding="utf-8",
            )
            with patch.object(validate_sources_health, "SOURCES_FILE", sources_path), \
                 patch.object(validate_sources_health, "HEALTH_FILE", health_path), \
                 patch.object(sys, "argv", ["validate_sources_health.py", "--strict"]), \
                 patch("builtins.print") as mocked_print:
                self.assertEqual(validate_sources_health.main(), 0)

            printed = " ".join(
                str(arg) for call in mocked_print.call_args_list for arg in call.args
            )
            self.assertIn("SOURCE HEALTH COMPLETE WITH ISSUES", printed)
            self.assertIn('"error": 1', printed)
            self.assertNotIn("SOURCE HEALTH OK", printed)

if __name__ == "__main__":
    unittest.main()
