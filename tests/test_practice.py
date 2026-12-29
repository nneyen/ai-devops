import subprocess
import sys
import unittest
from io import StringIO

from triage.analyzer import review
from triage.reporter import write_summary


class PracticeTests(unittest.TestCase):
    def test_scenarios(self):
        for scenario, symptom in [
            ("assertion", "assertion failed"),
            ("missing-module", "imported module"),
            ("missing-file", "file or directory"),
            ("syntax", "parse"),
            ("unknown", "unknown"),
            ("pass", None),
        ]:
            with self.subTest(scenario=scenario):
                result = subprocess.run(
                    [sys.executable, "examples/practice.py", scenario],
                    capture_output=True, text=True,
                )
                if symptom is None:
                    self.assertEqual(result.returncode, 0)
                    continue
                self.assertEqual(result.returncode, 1)
                summary = StringIO()
                write_summary(review(result.stderr.splitlines()), "practice", summary)
                self.assertIn(symptom, summary.getvalue())
                self.assertIn("3. ", summary.getvalue())
