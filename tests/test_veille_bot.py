"""Network-boundary tests for the legacy Veille RSS bot."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import requests

from pipeline.veille_bot import run_veille_bot


class TestVeilleBotFeedRequests(unittest.TestCase):
    @patch("pipeline.veille_bot.feedparser.parse")
    @patch("pipeline.veille_bot.requests.get")
    def test_active_feeds_use_explicit_timeout_and_parse_response_bytes(self, mock_get, mock_parse):
        response = Mock()
        response.content = b"<rss><channel /></rss>"
        response.raise_for_status.return_value = None
        mock_get.return_value = response
        mock_parse.return_value = SimpleNamespace(entries=[])

        alerts = run_veille_bot(enrich_html=False, max_items_per_feed=0)

        self.assertEqual(alerts, [])
        self.assertEqual(mock_get.call_count, 6)  # Hespress feeds are intentionally disabled.
        self.assertEqual(mock_parse.call_count, 6)
        for call in mock_get.call_args_list:
            self.assertEqual(call.kwargs["timeout"], 10)
            self.assertIn("User-Agent", call.kwargs["headers"])
        for call in mock_parse.call_args_list:
            self.assertEqual(call.args, (response.content,))

    @patch("pipeline.veille_bot.feedparser.parse")
    @patch("pipeline.veille_bot.requests.get")
    def test_diagnostics_report_counts_without_exposing_urls(self, mock_get, mock_parse):
        response = Mock()
        response.content = b"<rss />"
        response.status_code = 200
        response.raise_for_status.return_value = None
        mock_get.return_value = response
        mock_parse.return_value = SimpleNamespace(
            entries=[
                SimpleNamespace(title="Government reform in Morocco", link="https://example.org/a", summary="A relevant public policy update."),
                SimpleNamespace(title="", link="https://example.org/invalid", summary="Invalid test entry."),
            ],
            bozo=False,
        )

        diagnostics = []
        alerts = run_veille_bot(enrich_html=False, max_items_per_feed=2, diagnostics=diagnostics)

        self.assertEqual(len(diagnostics), 6)
        self.assertEqual(len(alerts), 1)
        first = diagnostics[0]
        self.assertEqual(first["status"], "ok")
        self.assertEqual(first["http_status"], 200)
        self.assertEqual(first["fetched_entries"], 2)
        self.assertEqual(first["selected_entries"], 2)
        self.assertEqual(first["examined_entries"], 2)
        self.assertEqual(first["accepted_entries"], 1)
        self.assertEqual(first["invalid_entries"], 1)
        self.assertNotIn("url", first)
        self.assertNotIn("https://", str(first))

    @patch("pipeline.veille_bot.requests.get", side_effect=requests.Timeout)
    def test_diagnostics_record_feed_errors_and_continue(self, mock_get):
        diagnostics = []
        alerts = run_veille_bot(enrich_html=False, diagnostics=diagnostics)

        self.assertEqual(alerts, [])
        self.assertEqual(len(diagnostics), 6)
        self.assertTrue(all(item["status"] == "error" for item in diagnostics))
        self.assertTrue(all(item["error_type"] == "Timeout" for item in diagnostics))
        self.assertTrue(all(item["duration_ms"] >= 0 for item in diagnostics))


if __name__ == "__main__":
    unittest.main()
