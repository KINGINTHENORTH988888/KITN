import unittest
from unittest.mock import Mock, patch

from scripts.validate_rss_sources_live import MAX_BYTES, inspect_feed_payload, validate_source


class TestRssLiveValidator(unittest.TestCase):
    def test_accepts_rss_with_items(self):
        payload = b"<rss version='2.0'><channel><item><title>Budget</title></item></channel></rss>"
        self.assertEqual(inspect_feed_payload(payload), (True, "1 notices détectées"))

    def test_accepts_atom_with_namespaced_entries(self):
        payload = b"<feed xmlns='http://www.w3.org/2005/Atom'><entry><title>Maroc</title></entry></feed>"
        self.assertEqual(inspect_feed_payload(payload), (True, "1 notices détectées"))

    def test_accepts_rdf_rss_root(self):
        payload = b"<rdf:RDF xmlns:rdf='http://www.w3.org/1999/02/22-rdf-syntax-ns#'><item /></rdf:RDF>"
        self.assertEqual(inspect_feed_payload(payload), (True, "1 notices détectées"))

    def test_rejects_html_even_when_it_contains_an_item_element(self):
        payload = b"<html><body><item>not a feed</item></body></html>"
        ok, detail = inspect_feed_payload(payload)
        self.assertFalse(ok)
        self.assertIn("non reconnu", detail)

    def test_rejects_malformed_xml(self):
        ok, detail = inspect_feed_payload(b"<rss><channel>")
        self.assertFalse(ok)
        self.assertIn("XML invalide", detail)

    def test_rejects_empty_feed(self):
        ok, detail = inspect_feed_payload(b"<rss><channel /></rss>")
        self.assertFalse(ok)
        self.assertIn("sans item/entry", detail)

    def test_rejects_payload_over_size_limit(self):
        ok, detail = inspect_feed_payload(b"x" * (MAX_BYTES + 1))
        self.assertFalse(ok)
        self.assertIn("trop volumineux", detail)

    def test_rejects_http_and_invalid_urls_without_network_access(self):
        for url in ("http://example.org/feed", "javascript:alert(1)", ""):
            with self.subTest(url=url):
                result = validate_source({"id": "sample", "url": url})
                self.assertEqual(result, ("sample", False, "URL HTTPS absente ou invalide"))

    def test_reads_one_byte_over_limit_to_detect_oversized_response(self):
        response = Mock()
        response.status = 200
        response.read.return_value = b"x" * (MAX_BYTES + 1)
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        with patch("scripts.validate_rss_sources_live.urllib.request.urlopen", return_value=response) as open_url:
            result = validate_source({"id": "oversized", "url": "https://example.org/feed"})
        open_url.assert_called_once()
        response.read.assert_called_once_with(MAX_BYTES + 1)
        self.assertFalse(result[1])
        self.assertIn("trop volumineux", result[2])


if __name__ == "__main__":
    unittest.main()
