"""Regression tests for every currently enabled KITN source dispatch."""
from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import pipeline.collectors as collectors


ROOT = Path(__file__).resolve().parents[1]
SOURCES_FILE = ROOT / "data" / "sources.json"

COLLECTOR_BY_TYPE = {
    "openalex": "collect_openalex",
    "emploi_public": "collect_emploi_public",
    "html_links": "collect_html_links",
    "rss_atom": "collect_rss_atom",
    "hal_api": "collect_hal_api",
    "hespress_news": "collect_hespress_news",
    "crossref": "collect_crossref",
    "world_bank_api": "collect_world_bank_api",
    "bank_al_maghrib": "collect_bank_al_maghrib",
    "hcp_labour_statistics": "collect_hcp_labour_statistics",
    "hcp_social_indicators_pdf": "collect_hcp_social_indicators",
    "mef_tand_statistics": "collect_mef_tand_statistics",
    "bank_al_maghrib_ckan": "collect_bank_al_maghrib_ckan",
}


class TestEnabledSourceDispatch(unittest.TestCase):
    def test_every_enabled_source_type_has_an_explicit_collector(self):
        sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
        active_sources = [
            source for source in sources
            if isinstance(source, dict) and source.get("enabled", True) is not False
        ]
        self.assertEqual(len(active_sources), 22)

        configured_types = {source.get("type") for source in active_sources}
        self.assertEqual(configured_types, set(COLLECTOR_BY_TYPE))

    def test_every_enabled_source_dispatches_to_its_collector_without_network(self):
        sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
        active_sources = [
            source for source in sources
            if isinstance(source, dict) and source.get("enabled", True) is not False
        ]

        for source in active_sources:
            with self.subTest(source_id=source.get("id"), source_type=source.get("type")):
                collector_name = COLLECTOR_BY_TYPE[source["type"]]
                with patch.object(collectors, collector_name, return_value=[]) as mocked:
                    result = collectors.collect_from_source(source)

                self.assertEqual(result, [])
                mocked.assert_called_once_with(source)


if __name__ == "__main__":
    unittest.main()
