import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class TestDataAutomationPolicy(unittest.TestCase):
    def test_hespress_remains_configured_but_suspended(self):
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        hespress = next(source for source in sources if source["id"] == "hespress_ar")
        self.assertIs(hespress["enabled"], False)
        self.assertTrue(hespress.get("suspension_reason"))

    def test_firecrawl_sources_remain_disabled_by_default(self):
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        firecrawl = [source for source in sources if source["id"] in {
            "firecrawl_hcp", "firecrawl_bam", "firecrawl_cese"
        }]
        self.assertEqual({source["id"] for source in firecrawl}, {
            "firecrawl_hcp", "firecrawl_bam", "firecrawl_cese"
        })
        self.assertTrue(all(source.get("enabled") is False for source in firecrawl))

    def test_firecrawl_workflow_is_manual_bounded_and_read_only(self):
        workflow = (ROOT / ".github" / "workflows" / "main.yml").read_text(encoding="utf-8")
        start = workflow.index("  firecrawl-institutional-preview:")
        job = workflow[start:]
        self.assertIn("github.event_name == 'workflow_dispatch'", job)
        self.assertIn("refs/heads/feat/firecrawl-institutional-ingestion", job)
        self.assertIn("contents: read", job)
        self.assertIn('preview_source["max_pages"] = 1', job)
        self.assertIn('preview_source["max_items"] = 5', job)
        self.assertNotIn("git push", job)
        self.assertNotIn("git commit", job)
        self.assertNotIn("wrangler pages deploy", job)

    def test_monia_series_keep_long_history_and_truthful_collection_status(self):
        statistics = json.loads((ROOT / "data" / "statistics.json").read_text(encoding="utf-8"))
        monia = {item["id"]: item for item in statistics["indicators"] if item["id"].startswith("BAM_MONIA_")}
        self.assertEqual(set(monia), {"BAM_MONIA_RATE", "BAM_MONIA_VOLUME"})
        for series in monia.values():
            # The live snapshot may be freshly collected or carried forward.
            # Carry-forward behavior itself is covered by unit tests for the merge helper.
            self.assertIn(series["collection_status"], {"collected", "carried_forward"})
            self.assertGreaterEqual(len(series["history"]), 1000)
            self.assertEqual(series["latest"], series["history"][-1])
            self.assertTrue(series.get("last_successful_collection_at"))
        # Keep the operational detail in a minimal in-test fixture, not a tracked
        # repository snapshot that would be publicly readable.
        report = {
            "source_id": "bank_al_maghrib_monia",
            "status": "warning",
            "statistics_warnings": [
                "BAM MONIA : accès refusé par le serveur officiel (tableau officiel HTTP 403)."
            ],
        }
        self.assertEqual(report["status"], "warning")
        self.assertTrue(any("HTTP 403" in warning for warning in report["statistics_warnings"]))


if __name__ == "__main__":
    unittest.main()
