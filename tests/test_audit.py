from pathlib import Path
import unittest
from audit_libero import audit

SAMPLE = (Path(__file__).resolve().parents[1] / "examples/synthetic.log").read_text()


class AuditTest(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(audit(SAMPLE, 2, 5)["per_task_successes"], [5, 4])

    def test_missing_summary(self):
        with self.assertRaisesRegex(ValueError, "expected 2 task"):
            audit(SAMPLE.replace("Current task success rate: 0.8\n", ""), 2, 5)

    def test_inconsistent_totals(self):
        with self.assertRaisesRegex(ValueError, "totals disagree"):
            audit(SAMPLE.replace("Total successes: 9", "Total successes: 8"), 2, 5)

    def test_inconsistent_percentage(self):
        with self.assertRaisesRegex(ValueError, "overall rate"):
            audit(SAMPLE.replace("90.0%", "80.0%"), 2, 5)

    def test_ambiguous_rates(self):
        with self.assertRaisesRegex(ValueError, "too imprecise"):
            audit('\n'.join(line for line in SAMPLE.splitlines() if not line.startswith('Success:')), 2, 500)
