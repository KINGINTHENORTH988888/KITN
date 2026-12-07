"""Unit tests for the optional Firecrawl institutional collector."""
import io
import json
import os
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

from pipeline.firecrawl_collector import collect_firecrawl_pages, _firecrawl_scrape_markdown
from pipeline.processors import process_raw_item


class TestFirecrawlCollector(unittest.TestCase):
    def setUp(self):
        self.source = {
            "id": "firecrawl_cese",
            "name": "Conseil économique, social et environnemental (CESE)",
            "domain": "www.cese.ma",
            "url": "https://www.cese.ma/",
            "listing_urls": ["https://www.cese.ma/avis-et-rapports"],
            "enabled": True,
            "max_items": 10,
            "min_anchor_length": 12,
            "default_doc_type": "rapport_institutionnel",
            "lang_hint": "fr",
        }

    def test_requires_api_key_without_leaking_it(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "FIRECRAWL_API_KEY"):
                collect_firecrawl_pages(self.source)

    def test_extracts_official_document_links_and_filters_external_noise(self):
        markdown = """
# Avis et rapports
[Quelle place du douar dans le développement rural ?](https://www.cese.ma/docs/quelle-place-du-douar-dans-le-developpement-rural/)
[Rapport annuel 2025](https://www.cese.ma/wp-content/uploads/2025/rapport-annuel-2025.pdf)
[External spam publication](https://example.com/docs/spam/)
[Contactez-nous](https://www.cese.ma/contact/)
[Accueil](https://www.cese.ma/)
"""
        with patch.dict(os.environ, {"FIRECRAWL_API_KEY": "test-secret"}), patch(
            "pipeline.firecrawl_collector._firecrawl_scrape_markdown",
            return_value=markdown,
        ) as scrape:
            items = collect_firecrawl_pages(self.source)

        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["title"], "Quelle place du douar dans le développement rural?")
        self.assertEqual(items[0]["url"], "https://www.cese.ma/docs/quelle-place-du-douar-dans-le-developpement-rural/")
        # Verify that the shared KITN relevance processor accepts official Moroccan records.
        self.assertTrue(all(process_raw_item(item, self.source) for item in items))
        self.assertTrue(items[1]["texte_integral_disponible"])
        self.assertEqual(items[1]["pdf_url"], "https://www.cese.ma/wp-content/uploads/2025/rapport-annuel-2025.pdf")
        scrape.assert_called_once()

    def test_deduplicates_links_and_respects_title_tokens(self):
        self.source["include_title_tokens"] = ["emploi", "travail"]
        markdown = """
[Rapport sur l'emploi au Maroc](https://www.cese.ma/docs/emploi-maroc/)
[Rapport sur l'emploi au Maroc - doublon](https://www.cese.ma/docs/emploi-maroc/)
[Publication sur les forêts](https://www.cese.ma/docs/forets/)
"""
        with patch.dict(os.environ, {"FIRECRAWL_API_KEY": "key"}), patch(
            "pipeline.firecrawl_collector._firecrawl_scrape_markdown",
            return_value=markdown,
        ):
            items = collect_firecrawl_pages(self.source)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Rapport sur l'emploi au Maroc")

    def test_hcp_style_include_tokens_reject_generic_navigation_labels(self):
        self.source["include_title_tokens"] = ["chiffres", "publication", "rapport", "statistique"]
        markdown = """
[Nos méthodologies](https://www.cese.ma/ressources/methodologies/)
[Concepts et définitions](https://www.cese.ma/ressources/concepts-definitions/)
[Le Maroc en chiffres 2026](https://www.cese.ma/publications/maroc-en-chiffres-2026/)
"""
        with patch.dict(os.environ, {"FIRECRAWL_API_KEY": "key"}), patch(
            "pipeline.firecrawl_collector._firecrawl_scrape_markdown",
            return_value=markdown,
        ):
            items = collect_firecrawl_pages(self.source)

        self.assertEqual([item["title"] for item in items], ["Le Maroc en chiffres 2026"])

    def test_rejects_nested_image_alt_text_and_image_asset_links(self):
        markdown = """
[![Photo illustrative du rapport annuel](https://www.cese.ma/wp-content/uploads/photo.jpg)](https://www.cese.ma/avis/rapport-annuel/)
[Image: couverture du rapport](https://www.cese.ma/images/couverture.png)
[Rapport annuel 2025](https://www.cese.ma/avis/rapport-annuel/)
"""
        with patch.dict(os.environ, {"FIRECRAWL_API_KEY": "key"}), patch(
            "pipeline.firecrawl_collector._firecrawl_scrape_markdown",
            return_value=markdown,
        ):
            items = collect_firecrawl_pages(self.source)

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Rapport annuel 2025")
        self.assertFalse(items[0]["title"].startswith("!["))

    def test_deduplicates_canonical_urls_and_title_variants_across_pages(self):
        self.source["listing_urls"] = [
            "https://www.cese.ma/avis-et-rapports",
            "https://www.cese.ma/actualites",
        ]
        first_page = "[Rapport annuel 2025](https://www.cese.ma/publications/rapport-annuel-2025/)"
        second_page = """
[Rapport annuel 2025](https://www.cese.ma/publications/rapport-annuel-2025)
[Rapport annuel 2025](https://www.cese.ma/publications/rapport-annuel-2025/?utm_source=newsletter)
"""
        with patch.dict(os.environ, {"FIRECRAWL_API_KEY": "key"}), patch(
            "pipeline.firecrawl_collector._firecrawl_scrape_markdown",
            side_effect=[first_page, second_page],
        ):
            items = collect_firecrawl_pages(self.source)

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["url"], "https://www.cese.ma/publications/rapport-annuel-2025/")

    def test_uses_configured_secret_name_and_multiple_listing_pages(self):
        self.source["api_key_env"] = "KITN_TEST_FIRECRAWL_KEY"
        self.source["listing_urls"] = [
            "https://www.cese.ma/avis-et-rapports",
            "https://www.cese.ma/actualites",
        ]
        with patch.dict(os.environ, {"KITN_TEST_FIRECRAWL_KEY": "key"}), patch(
            "pipeline.firecrawl_collector._firecrawl_scrape_markdown",
            return_value="[Rapport de test institutionnel](https://www.cese.ma/docs/rapport-test/)",
        ) as scrape:
            items = collect_firecrawl_pages(self.source)
        self.assertEqual(len(items), 1)
        self.assertEqual(scrape.call_count, 2)

    def test_firecrawl_api_key_is_sent_only_as_bearer_header(self):
        class FakeResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return b'{"success":true,"data":{"markdown":"# Listing"}}'

        with patch("pipeline.firecrawl_collector.urlopen", return_value=FakeResponse()) as open_url:
            self.assertEqual(_firecrawl_scrape_markdown("https://www.cese.ma/avis-et-rapports", "private-test-key"), "# Listing")
        request = open_url.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer private-test-key")
        self.assertNotIn("private-test-key", request.full_url)

    def test_redacts_api_key_from_provider_error_bodies(self):
        secret = "private-test-key"
        error = HTTPError(
            "https://api.firecrawl.dev/v2/scrape",
            401,
            "Unauthorized",
            hdrs=None,
            fp=io.BytesIO(json.dumps({"error": f"invalid token {secret}"}).encode("utf-8")),
        )
        with patch("pipeline.firecrawl_collector.urlopen", side_effect=error):
            with self.assertRaises(RuntimeError) as raised:
                _firecrawl_scrape_markdown("https://www.cese.ma/avis-et-rapports", secret)
        self.assertNotIn(secret, str(raised.exception))
        self.assertIn("[REDACTED]", str(raised.exception))

    def test_rejects_http_and_unlisted_external_hosts(self):
        markdown = """
[Rapport HTTP non sécurisé](http://www.cese.ma/docs/rapport/)
[Document hébergé ailleurs](https://example.com/docs/rapport/)
"""
        with patch.dict(os.environ, {"FIRECRAWL_API_KEY": "key"}), patch(
            "pipeline.firecrawl_collector._firecrawl_scrape_markdown",
            return_value=markdown,
        ):
            self.assertEqual(collect_firecrawl_pages(self.source), [])


if __name__ == "__main__":
    unittest.main()
