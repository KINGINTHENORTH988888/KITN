"""Fail-fast validation for enabled collector configuration."""
import json
import unittest
from pathlib import Path

from pipeline.run_pipeline import _select_active_sources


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


if __name__ == "__main__":
    unittest.main()
