import copy
import json
import unittest
from pathlib import Path

from pipeline.run_pipeline import _apply_veille_classification


ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = ROOT / "data" / "index" / "search-index.json"
PUBLIC_INDEX_PATH = ROOT / "public" / "data" / "index" / "search-index.json"

EDITORIAL_INDIRECT_IDS = {
    "kitn_d014b7f67a6379ea",
    "kitn_16f530cdb2f1c6e3",
    "kitn_393a4657365a4a3f",
}

VERIFIED_DIRECT_IDS = {
    "kitn_759ab0d00a07af85",
    "kitn_9878c72fb30815c8",
    "kitn_4df2240d4512f36e",
    "kitn_34303293463201f7",
    "kitn_890022c59fc38e69",
    "kitn_cfde4b80381705b1",
    "kitn_fe0387dcecfd6c19",
    "kitn_8219aea4ca9fc7ac",
    "veille_07fbe751f0b100",
}


class TestVeilleMoroccoEvidenceOverrides(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        cls.public_index_text = PUBLIC_INDEX_PATH.read_text(encoding="utf-8")
        cls.items = {
            item["id"]: item
            for item in cls.index["items"]
            if isinstance(item, dict) and item.get("id")
        }

    def test_verified_override_records_have_primary_article_provenance(self):
        for item_id in VERIFIED_DIRECT_IDS:
            with self.subTest(item_id=item_id):
                item = self.items[item_id]
                evidence = item.get("lien_maroc_verification") or {}
                self.assertEqual(item.get("lien_maroc"), "direct")
                self.assertEqual(item.get("lien_maroc_override"), "direct")
                self.assertEqual(evidence.get("statut"), "verifiee")
                self.assertEqual(evidence.get("date_verification"), "2026-12-13")
                self.assertEqual(evidence.get("source_url"), item.get("url_publication"))
                self.assertTrue(evidence.get("motif"))

    def test_production_classifier_respects_verified_editorial_overrides(self):
        for item_id in VERIFIED_DIRECT_IDS:
            with self.subTest(item_id=item_id):
                item = copy.deepcopy(self.items[item_id])
                result = _apply_veille_classification(
                    item, is_official=False, now_iso="2026-12-13T00:00:00Z"
                )
                self.assertEqual(result.get("lien_maroc"), "direct")

    def test_editorially_justified_indirect_records_keep_explicit_provenance(self):
        for item_id in EDITORIAL_INDIRECT_IDS:
            with self.subTest(item_id=item_id):
                item = self.items[item_id]
                evidence = item.get("lien_maroc_verification") or {}
                self.assertEqual(item.get("lien_maroc"), "indirect_comparatif")
                self.assertEqual(item.get("lien_maroc_override"), "indirect_comparatif")
                self.assertEqual(evidence.get("statut"), "justifiee_editorialement")
                self.assertEqual(evidence.get("source_url"), item.get("url_publication"))
                self.assertIn("Pertinence indirecte", evidence.get("motif", ""))

    def test_production_classifier_respects_indirect_editorial_overrides(self):
        for item_id in EDITORIAL_INDIRECT_IDS:
            with self.subTest(item_id=item_id):
                item = copy.deepcopy(self.items[item_id])
                result = _apply_veille_classification(
                    item, is_official=False, now_iso="2026-12-13T00:00:00Z"
                )
                self.assertEqual(result.get("lien_maroc"), "indirect_comparatif")

    def test_public_search_index_mirror_matches_canonical_index(self):
        canonical_text = INDEX_PATH.read_text(encoding="utf-8")
        self.assertEqual(self.public_index_text, canonical_text)

    def test_preview_records_keep_unique_stable_ids(self):
        veille = [
            item for item in self.index["items"]
            if isinstance(item, dict) and item.get("espace") == "veille"
        ]
        ids = [str(item.get("id") or "") for item in veille]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(ids))


if __name__ == "__main__":
    unittest.main()
