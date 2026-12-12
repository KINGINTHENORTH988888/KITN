"""Network-boundary tests for the legacy Veille RSS bot."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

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


if __name__ == "__main__":
    unittest.main()
