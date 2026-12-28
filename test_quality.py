import unittest
from demo import audit, ROWS, MAPPING


class QualityTests(unittest.TestCase):
    def test_denominators(self):
        report = audit(ROWS, MAPPING)
        self.assertEqual(report["code_rate"], 2/3)
        self.assertEqual(report["event_coverage"], 5/6)

    def test_multiple_issues(self):
        report = audit(ROWS, MAPPING)
        self.assertEqual((report["failed"], report["violations"]), (3, 6))
        self.assertEqual(report["issues"][0]["row"], 5)

    def test_empty_and_null(self):
        for rows in [[], [(None,)*5]]:
            self.assertIsNone(audit(rows, {})["event_coverage"])

    def test_zero_is_unmapped(self):
        self.assertEqual(audit(ROWS, {"A": 0})["event_coverage"], 0)
