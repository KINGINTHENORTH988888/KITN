"""Network-boundary tests for the Veille RSS bot."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import requests

from pipeline.veille_bot import run_veille_bot

ACTIVE_FEED = [{
    "id": "test_feed",
    "nom": "Test feed",
    "url": "https://example.org/feed",
    "langue": "fr",
    "priorite_source": "elevee",
    "officiel": False,
    "domaine_defaut": "institutions_gouvernance",
}]


class TestVeilleBotFeedRequests(unittest.TestCase):
    @patch("pipeline.veille_bot.VEILLE_FEEDS", ACTIVE_FEED)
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
        mock_get.assert_called_once()
        self.assertEqual(mock_parse.call_count, 1)
        self.assertEqual(mock_get.call_args.kwargs["timeout"], 10)
        self.assertIn("User-Agent", mock_get.call_args.kwargs["headers"])
        mock_parse.assert_called_once_with(response.content)

    @patch("pipeline.veille_bot.VEILLE_FEEDS", ACTIVE_FEED)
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

        self.assertEqual(len(diagnostics), 1)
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

    @patch("pipeline.veille_bot.VEILLE_FEEDS", ACTIVE_FEED)
    @patch("pipeline.veille_bot.requests.get", side_effect=requests.Timeout)
    def test_diagnostics_record_feed_errors_and_continue(self, mock_get):
        diagnostics = []
        alerts = run_veille_bot(enrich_html=False, diagnostics=diagnostics)

        self.assertEqual(alerts, [])
        self.assertEqual(len(diagnostics), 1)
        self.assertEqual(diagnostics[0]["status"], "error")
        self.assertEqual(diagnostics[0]["error_type"], "Timeout")
        self.assertGreaterEqual(diagnostics[0]["duration_ms"], 0)

    @patch("pipeline.veille_bot.requests.get")
    def test_suspended_feeds_are_reported_without_network_requests(self, mock_get):
        diagnostics = []
        alerts = run_veille_bot(enrich_html=False, diagnostics=diagnostics)

        self.assertEqual(alerts, [])
        mock_get.assert_not_called()
        suspended = {item["feed_id"]: item for item in diagnostics}
        self.assertEqual(len(suspended), 6)
        self.assertTrue(all(item["status"] == "disabled" for item in suspended.values()))
        self.assertTrue(all(item["http_status"] is None for item in suspended.values()))
        self.assertTrue(all(item["disabled_reason"] for item in suspended.values()))
