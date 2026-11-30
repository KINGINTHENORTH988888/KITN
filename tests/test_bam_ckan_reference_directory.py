import json
import unittest
from unittest.mock import patch

from pipeline.collectors import _bam_ckan_is_reference_directory, collect_bank_al_maghrib_ckan


class TestBamCkanReferenceDirectory(unittest.TestCase):
    def test_recognizes_official_bank_branch_directory_headers(self):
        rows = [
            [
                "REGION",
                "PREFECTURE / PROVINCE",
                "LOCALITE",
                "BANQUE",
                "CATEGORIE",
                "CODE GUICHET",
                "NOM GUICHET",
                "ADRESSE GUICHET",
            ],
            ["BENI MELLAL-KHENIFRA", "AZILAL", "AFOURAR", "AL BARID BANK", "BANQUE CONVENTIONNELLE", "0850811", "AFOURER", "AFOURER"],
        ]
        self.assertTrue(_bam_ckan_is_reference_directory(rows))

    def test_normalizes_header_case_and_whitespace(self):
        rows = [
            [
                " region ",
                "PREFECTURE  /  PROVINCE",
                "LOCALITE",
                " banque ",
                "CATEGORIE",
                "CODE GUICHET",
                "NOM GUICHET",
                "ADRESSE GUICHET",
            ],
        ]
        self.assertTrue(_bam_ckan_is_reference_directory(rows))

    def test_scans_header_rows_within_the_first_forty_rows(self):
        headers = [
            "REGION",
            "PREFECTURE / PROVINCE",
            "LOCALITE",
            "BANQUE",
            "CATEGORIE",
            "CODE GUICHET",
            "NOM GUICHET",
            "ADRESSE GUICHET",
        ]
        self.assertTrue(_bam_ckan_is_reference_directory([[] for _ in range(39)] + [headers]))
        self.assertFalse(_bam_ckan_is_reference_directory([[] for _ in range(40)] + [headers]))

    def test_does_not_classify_a_time_series_table_as_a_reference_directory(self):
        rows = [
            ["Indicateur", "2024", "2025", "2026"],
            ["Crédits bancaires", "100", "110", "120"],
        ]
        self.assertFalse(_bam_ckan_is_reference_directory(rows))

    @patch("pipeline.collectors._xlsx_read_sheets")
    @patch("pipeline.collectors._fetch_bytes")
    @patch("pipeline.collectors._fetch_text")
    def test_reference_only_catalogue_returns_empty_without_collection_error(
        self, fetch_text, fetch_bytes, read_sheets
    ):
        headers = [
            "REGION",
            "PREFECTURE / PROVINCE",
            "LOCALITE",
            "BANQUE",
            "CATEGORIE",
            "CODE GUICHET",
            "NOM GUICHET",
            "ADRESSE GUICHET",
        ]
        fetch_text.return_value = json.dumps({
            "success": True,
            "result": {
                "results": [{
                    "title": "Détail Implantation Bancaire",
                    "resources": [{
                        "format": "XLSX",
                        "state": "active",
                        "url": "https://example.test/bam-branches.xlsx",
                        "name": "Détail_Implantation_Bancaire_2025.xlsx",
                    }],
                }]
            },
        })
        fetch_bytes.return_value = b"mock-xlsx"
        read_sheets.return_value = [("Feuil1", [headers])]

        result = collect_bank_al_maghrib_ckan({"max_datasets": 1})

        self.assertEqual(result, [])
        fetch_bytes.assert_called_once()

    @patch("pipeline.collectors._fetch_bytes")
    @patch("pipeline.collectors._fetch_text")
    def test_real_download_failure_is_not_hidden_by_reference_directory_handling(
        self, fetch_text, fetch_bytes
    ):
        fetch_text.return_value = json.dumps({
            "success": True,
            "result": {
                "results": [{
                    "title": "Jeu BAM",
                    "resources": [{
                        "format": "XLSX",
                        "state": "active",
                        "url": "https://example.test/broken.xlsx",
                    }],
                }]
            },
        })
        fetch_bytes.side_effect = OSError("download failed")

        with self.assertRaisesRegex(RuntimeError, "download failed"):
            collect_bank_al_maghrib_ckan({"max_datasets": 1})

    def test_requires_the_full_reference_header_signature(self):
        rows = [
            ["REGION", "BANQUE", "LOCALITE"],
            ["Rabat-Salé-Kénitra", "Bank", "Rabat"],
        ]
        self.assertFalse(_bam_ckan_is_reference_directory(rows))


if __name__ == "__main__":
    unittest.main()
