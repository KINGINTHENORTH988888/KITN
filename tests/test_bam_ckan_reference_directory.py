import unittest

from pipeline.collectors import _bam_ckan_is_reference_directory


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

    def test_does_not_classify_a_time_series_table_as_a_reference_directory(self):
        rows = [
            ["Indicateur", "2024", "2025", "2026"],
            ["Crédits bancaires", "100", "110", "120"],
        ]
        self.assertFalse(_bam_ckan_is_reference_directory(rows))

    def test_requires_the_full_reference_header_signature(self):
        rows = [
            ["REGION", "BANQUE", "LOCALITE"],
            ["Rabat-Salé-Kénitra", "Bank", "Rabat"],
        ]
        self.assertFalse(_bam_ckan_is_reference_directory(rows))


if __name__ == "__main__":
    unittest.main()
