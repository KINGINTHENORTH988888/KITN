import unittest
from scripts.validate_sources_health import error_ratio_exceeded

def res(ok, warn, err):
    return {"health_rows": ok + warn + err,
            "health_status_counts": {"ok": ok, "warning": warn, "error": err}}

class TestErrorRatio(unittest.TestCase):
    def test_disabled_by_default(self):
        self.assertFalse(error_ratio_exceeded(res(0, 0, 20), None))
    def test_all_sources_in_error_fails(self):
        self.assertTrue(error_ratio_exceeded(res(0, 0, 20), 0.5))
    def test_threshold_is_strictly_exceeded(self):
        self.assertFalse(error_ratio_exceeded(res(10, 0, 10), 0.5))
        self.assertTrue(error_ratio_exceeded(res(9, 0, 11), 0.5))
    def test_warnings_do_not_count_as_errors(self):
        self.assertFalse(error_ratio_exceeded(res(0, 20, 0), 0.5))
    def test_empty_report_is_left_to_coverage_check(self):
        self.assertFalse(error_ratio_exceeded(res(0, 0, 0), 0.5))
