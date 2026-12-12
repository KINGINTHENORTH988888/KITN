import unittest
from datetime import datetime, timezone

from scripts.export_source_health import build_export


class ExportSourceHealthTests(unittest.TestCase):
    def setUp(self):
        self.report = {
            "updated_at": "2026-12-12T16:02:00Z",
            "active_sources": 1,
            "total_fetched": 4,
            "total_accepted": 2,
            "sources": [{
                "source_id": "source_a",
                "source_name": "Source A",
                "domain": "example.ma",
                "target_space": "veille",
                "type": "rss",
                "status": "warning",
                "stage": "collecte_partielle",
                "duration_ms": 1200,
                "fetch_duration_ms": 700,
                "processing_duration_ms": 500,
                "fetched": 4,
                "accepted": 2,
                "statistics_collected": 0,
                "regional_statistics_collected": 0,
                "error": "private diagnostic text",
                "statistics_warnings": ["private warning"],
                "url": "https://example.ma/feed?token=secret",
            }],
        }

    def test_exports_only_allowlisted_fields(self):
        result = build_export(
            self.report,
            run_id="123",
            commit="abcdef1234567",
            branch="feature/test",
            generated_at=datetime(2026, 12, 12, tzinfo=timezone.utc),
        )
        row = result["sources"][0]
        self.assertEqual(result["summary"]["warning"], 1)
        self.assertEqual(row["fetched"], 4)
        self.assertEqual(row["error_category"], "runtime_error")
        self.assertNotIn("error", row)
        self.assertNotIn("statistics_warnings", row)
        self.assertNotIn("url", row)
        self.assertNotIn("secret", str(result))

    def test_non_relevant_documents_are_not_reported_as_runtime_errors(self):
        self.report["sources"][0]["stage"] = "aucun_document_pertinent"
        self.report["sources"][0]["error"] = "Des éléments ont été collectés, mais aucun n'a passé les contrôles de pertinence."
        result = build_export(self.report)
        self.assertEqual(result["sources"][0]["error_category"], "none")

    def test_exports_exception_class_without_private_message(self):
        self.report["sources"][0]["status"] = "error"
        self.report["sources"][0]["error"] = "HTTPError: private URL and token=secret"
        self.report["sources"][0]["error_type"] = "HTTPError"
        result = build_export(self.report)
        row = result["sources"][0]
        self.assertEqual(row["error_type"], "HTTPError")
        self.assertNotIn("private URL", str(result))
        self.assertNotIn("secret", str(result))

    def test_exports_safe_exception_location_without_absolute_paths(self):
        self.report["sources"][0]["status"] = "error"
        self.report["sources"][0]["error_type"] = "TypeError"
        self.report["sources"][0]["error_location"] = "collectors.py:123:collect_html_links"
        result = build_export(self.report)
        row = result["sources"][0]
        self.assertEqual(row["error_location"], "collectors.py:123:collect_html_links")
        self.report["sources"][0]["error_location"] = "/home/runner/work/KITN/pipeline/collectors.py:123:collect_html_links"
        result = build_export(self.report)
        self.assertEqual(result["sources"][0]["error_location"], "unknown")
        self.assertNotIn("/home/runner", str(result))

    def test_rejects_unsafe_exception_class_name(self):
        self.report["sources"][0]["error_type"] = "HTTPError: token=secret"
        result = build_export(self.report)
        self.assertEqual(result["sources"][0]["error_type"], "unknown")
        self.assertNotIn("secret", str(result))

    def test_exports_safe_http_error_category_without_message(self):
        self.report["sources"][0]["status"] = "error"
        self.report["sources"][0]["error"] = "HTTP Error 403: Forbidden at https://private.example/path?token=secret"
        result = build_export(self.report)
        row = result["sources"][0]
        self.assertEqual(row["error_category"], "http_403")
        self.assertNotIn("Forbidden", str(result))
        self.assertNotIn("private.example", str(result))
        self.assertNotIn("secret", str(result))

    def test_classifies_url_error_as_network_error(self):
        self.report["sources"][0]["status"] = "error"
        self.report["sources"][0]["error"] = ""
        self.report["sources"][0]["error_type"] = "URLError"
        result = build_export(self.report)
        row = result["sources"][0]
        self.assertEqual(row["error_category"], "network_error")
        self.assertEqual(row["error_type"], "URLError")

    def test_classifies_timeout_without_leaking_message(self):
        self.report["sources"][0]["status"] = "error"
        self.report["sources"][0]["error"] = "TimeoutError: request timed out after 20 seconds"
        result = build_export(self.report)
        self.assertEqual(result["sources"][0]["error_category"], "timeout")
        self.assertNotIn("timed out", str(result))

    def test_rejects_inconsistent_aggregate(self):
        self.report["total_fetched"] = 5
        with self.assertRaisesRegex(ValueError, "total_fetched"):
            build_export(self.report)

    def test_rejects_unknown_status(self):
        self.report["sources"][0]["status"] = "unknown"
        with self.assertRaisesRegex(ValueError, "Statut invalide"):
            build_export(self.report)

    def test_rejects_naive_timestamp(self):
        self.report["updated_at"] = "2026-12-12T16:02:00"
        with self.assertRaisesRegex(ValueError, "Fuseau horaire"):
            build_export(self.report)

    def test_rejects_accepted_above_fetched(self):
        self.report["sources"][0]["accepted"] = 5
        self.report["total_accepted"] = 5
        with self.assertRaisesRegex(ValueError, "dépasse"):
            build_export(self.report)


if __name__ == "__main__":
    unittest.main()
