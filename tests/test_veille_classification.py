import unittest

from pipeline.run_pipeline import _score_pertinence_0_100


class VeillePertinenceScoreTests(unittest.TestCase):
    def test_internal_score_is_normalized_to_index_scale(self):
        self.assertEqual(_score_pertinence_0_100(2.0), 20.0)
        self.assertEqual(_score_pertinence_0_100(4.3), 43.0)
        self.assertEqual(_score_pertinence_0_100(0.315), 3.15)

    def test_score_is_bounded_to_zero_through_one_hundred(self):
        self.assertEqual(_score_pertinence_0_100(-2.0), 0.0)
        self.assertEqual(_score_pertinence_0_100(15.0), 100.0)


if __name__ == "__main__":
    unittest.main()
