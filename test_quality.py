import unittest

from demo import MAPPING, ROWS, audit


class QualityTests(unittest.TestCase):
    def test_denominators(self):
        report = audit(ROWS, MAPPING)
        self.assertEqual(report["code_rate"], 2 / 3)
        self.assertEqual(report["event_coverage"], 5 / 6)

    def test_multiple_issues(self):
        report = audit(ROWS, MAPPING)
        self.assertEqual((report["failed"], report["violations"]), (3, 6))
        self.assertEqual(report["issues"][0]["row"], 5)

    def test_empty_and_null(self):
        for rows in [[], [(None,) * 5]]:
            self.assertIsNone(audit(rows, {})["event_coverage"])

    def test_zero_is_unmapped(self):
        self.assertEqual(audit(ROWS, {"A": 0})["event_coverage"], 0)

    def test_issue_limit_keeps_counts(self):
        r = audit(ROWS, MAPPING, max_issues=1)
        self.assertEqual((len(r["issues"]), r["omitted"], r["failed"]), (1, 2, 3))
        self.assertEqual(r["rules"], audit(ROWS, MAPPING)["rules"])

    def test_concept_type(self):
        for invalid in (-1, True, "0", "101"):
            self.assertEqual(audit(ROWS, {"A": invalid})["code_rate"], 0)

    def test_blank_values(self):
        r = audit([(" ", "000000001", " ", "2025-01-01", "2025-01-01")], {})
        self.assertEqual(r["rules"], {"missing_event": 1, "missing_code": 1})

    def test_threshold(self):
        from report import evaluate

        limits = {
            "max_failed_rate": 3 / 7,
            "min_code_rate": 2 / 3,
            "min_event_coverage": 5 / 6,
        }
        self.assertTrue(
            all(r[-1] == "PASS" for r in evaluate(audit(ROWS, MAPPING), limits))
        )
        self.assertTrue(
            all(r[-1] == "NO_DATA" for r in evaluate(audit([], {}), limits))
        )

    def test_config(self):
        from report import evaluate

        with self.assertRaises(ValueError):
            evaluate(audit([], {}), {})

    def test_markdown(self):
        from tempfile import TemporaryDirectory

        from report import Path, write

        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "out.md"
            self.assertFalse(write(ROWS, MAPPING, p))
            self.assertEqual(p.read_text(encoding="utf-8").count("FAIL"), 2)
