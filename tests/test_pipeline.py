import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from triage.analyzer import review


class PipelineTests(unittest.TestCase):
    def test_failure_signatures(self):
        cases = [
            ("AssertionError", "assertion"),
            ("AssertionError: expected 2", "assertion"),
            ("ModuleNotFoundError: No module named 'demo'", "imported module"),
            ("ImportError: cannot import name 'foo'", "requested name"),
            ("SyntaxError: invalid syntax", "parse"),
            ("IndentationError: unexpected indent", "parse"),
            ("TabError: inconsistent use of tabs and spaces", "parse"),
            ("FileNotFoundError: [Errno 2] No such file", "missing"),
            ("PermissionError: [Errno 13] Permission denied", "permission"),
            ("Error: DATABASE_URL is not set", "DATABASE_URL"),
            ("Error: Cannot find module 'express'", "resolve"),
            ('error: deployment "web" exceeded its progress deadline', "deadline"),
            ("FAILED (errors=1)", "unknown"),
            ("Process completed with exit code 1.", "unknown"),
            ("TimeoutError: operation timed out", "unknown"),
        ]
        for line, expected in cases:
            with self.subTest(line=line):
                self.assertIn(expected, review([line])["issue"])

    def test_real_unittest_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            log = root / "unit.log"
            summary = root / "summary.md"
            (root / "test_demo.py").write_text(
                "import unittest\nclass Demo(unittest.TestCase):\n"
                "    def test_value(self):\n        self.assertEqual('PRIVATE_FIXTURE', 'expected')\n"
            )
            with log.open("w") as output:
                failure = subprocess.run(
                    [sys.executable, "-m", "unittest", "discover", "-s", folder],
                    stdout=output, stderr=subprocess.STDOUT,
                )
            self.assertEqual(failure.returncode, 1)
            self.assertIn("PRIVATE_FIXTURE", log.read_text())
            result = subprocess.run(
                [sys.executable, "-m", "triage.cli", str(log), "--summary", "unit"],
                env={**os.environ, "GITHUB_STEP_SUMMARY": str(summary)},
                check=True, capture_output=True, text=True,
            )
            report = summary.read_text()
            self.assertIn("Unit tests failed", report)
            self.assertIn("assertion failed", report)
            self.assertIn("3. ", report)
            self.assertNotIn("PRIVATE_FIXTURE", report + result.stdout + result.stderr)
