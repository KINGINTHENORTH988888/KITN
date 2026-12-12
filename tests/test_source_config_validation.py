"""Fail-fast validation for enabled collector configuration."""
import json
import unittest
from pathlib import Path

from pipeline.run_pipeline import _select_active_sources
from scripts.diagnose_source_transport import TARGET_IDS, select_diagnostic_sources
from scripts.probe_source_alternates import select_enabled_candidates


ROOT = Path(__file__).resolve().parents[1]


class TestSelectActiveSources(unittest.TestCase):
    def test_current_configuration_has_unique_enabled_sources(self):
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        active = _select_active_sources(sources)
        self.assertGreater(len(active), 0)
        self.assertEqual(len({source["id"] for source in active}), len(active))

    def test_rejects_non_boolean_enabled_flag(self):
        with self.assertRaisesRegex(ValueError, "enabled.*booléen"):
            _select_active_sources([{"id": "source-a", "enabled": "false"}])

    def test_rejects_missing_id_on_enabled_source(self):
        with self.assertRaisesRegex(ValueError, "identifiant 'id' obligatoire"):
            _select_active_sources([{"name": "Source sans identifiant"}])

    def test_rejects_duplicate_enabled_ids_after_whitespace_normalization(self):
        with self.assertRaisesRegex(ValueError, "dupliqué"):
            _select_active_sources([
                {"id": "source-a", "enabled": True},
                {"id": " source-a ", "enabled": True},
            ])

    def test_ignores_disabled_sources_even_if_their_ids_repeat(self):
        active = _select_active_sources([
            {"id": "source-a", "enabled": True},
            {"id": "source-a", "enabled": False},
            {"enabled": False},
        ])
        self.assertEqual([source["id"] for source in active], ["source-a"])

    def test_defaults_missing_enabled_flag_to_enabled(self):
        active = _select_active_sources([{"id": "legacy-source"}])
        self.assertEqual(len(active), 1)

    def test_ministry_news_sources_use_verified_official_listing_endpoints(self):
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        by_id = {source["id"]: source for source in sources}

        men = by_id["ministere_education_communiques"]
        self.assertTrue(men["official"])
        self.assertEqual(
            men["url"],
            "https://www.men.gov.ma/fr/communiqu%C3%A9s?page=0",
        )
        self.assertEqual(men["listing_urls"], [men["url"]])

        mem = by_id["ministere_energie_communiques"]
        self.assertTrue(mem["official"])
        self.assertEqual(mem["domain"], "www.mem.gov.ma")
        self.assertEqual(
            mem["url"],
            "https://www.mem.gov.ma/Pages/CommuniquesDePresse.html",
        )
        self.assertEqual(mem["listing_urls"], [mem["url"]])

        for source in (men, mem):
            with self.subTest(source_id=source["id"]):
                self.assertFalse(source["fetch_details"])
                self.assertEqual(source["fetch_attempts"], 2)
                self.assertEqual(source["fetch_timeout_seconds"], 15)


    def test_persistently_unreachable_sources_are_suspended_not_deleted(self):
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        by_id = {source["id"]: source for source in sources}
        suspended_ids = {
            "interieur_maroc",
            "map_actualite",
            "medias24_maroc",
            "le_economiste_maroc",
            "ministere_education_communiques",
            "ministere_energie_communiques",
        }
        for source_id in suspended_ids:
            with self.subTest(source_id=source_id):
                self.assertIn(source_id, by_id)
                self.assertFalse(by_id[source_id]["enabled"])
                self.assertTrue(by_id[source_id].get("suspension_reason"))
        active_ids = {source["id"] for source in _select_active_sources(sources)}
        self.assertTrue(suspended_ids.isdisjoint(active_ids))


    def test_suspended_sources_are_not_probed_by_transport_or_alternate_diagnostics(self):
        sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
        selected, suspended = select_diagnostic_sources(sources)
        self.assertEqual(selected, [])
        self.assertEqual(set(suspended), TARGET_IDS)

        candidates, skipped = select_enabled_candidates(sources)
        self.assertTrue(TARGET_IDS.isdisjoint({candidate[0] for candidate in candidates}))
        self.assertTrue(TARGET_IDS.issubset(set(skipped)))


if __name__ == "__main__":
    unittest.main()
