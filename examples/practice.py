"""Run a controlled failure without network access or project changes."""
import argparse
import importlib
import tempfile
import unittest
from pathlib import Path


def run(scenario):
    if scenario == "missing-module":
        importlib.import_module("pipeline_practice_missing_dependency")
    elif scenario == "missing-file":
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "missing.json").read_text()
    elif scenario == "syntax":
        compile("if True print(4)", "<practice>", "exec")
    elif scenario == "unknown":
        raise SystemExit(1)
    else:
        expected = 5 if scenario == "assertion" else 4
        unittest.TestCase().assertEqual(2 + 2, expected)
        print("Practice test passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", choices=[
        "pass", "assertion", "missing-module", "missing-file", "syntax", "unknown"
    ])
    run(parser.parse_args().scenario)
