import re

from .sanitizer import sanitize

RULES = [
    (r"^AssertionError(?::|$)", "A test assertion failed.",
     ["Possible cause — Outdated expectation. Compare the expected and actual results locally.",
      "Possible cause — Unexpected fixture data. Check the fixture and input data for the failing case.",
      "Possible cause — Behavior regression. Review recent changes to the behavior under test."]),
    (r"^ModuleNotFoundError: No module named ", "Python could not locate an imported module.",
     ["Possible cause — Incorrect module path. Check the module spelling and package path.",
      "Possible cause — Missing dependency. Check whether CI installed the test dependencies.",
      "Possible cause — Different Python environment. Compare the CI interpreter and working directory with the local run."]),
    (r"^ImportError: cannot import name ", "Python could not import a requested name.",
     ["Possible cause — Renamed export. Check the exported name in the target module.",
      "Possible cause — Dependency version mismatch. Compare dependency versions with the lockfile.",
      "Possible cause — Circular import. Inspect the traceback locally for a circular import."]),
    (r"^(?:Syntax|Indentation|Tab)Error:", "Python could not parse a source file.",
     ["Possible cause — Malformed expression. Inspect the indicated source line and the preceding line.",
      "Possible cause — Inconsistent indentation. Check indentation and unmatched delimiters.",
      "Possible cause — Unsupported Python syntax. Compare the CI Python version with the syntax used."]),
    (r"^FileNotFoundError: ", "A required file or directory was missing.",
     ["Possible cause — Different working directory. Check the working directory.", "Possible cause — Incorrect path or filename. Check the spelling and case of the path.",
      "Possible cause — Missing build output. Verify that the preceding step produced the expected file."]),
    (r"^PermissionError: ", "Python reported a permission error.",
     ["Possible cause — Restricted operation. Identify the denied operation in the local traceback.",
      "Possible cause — File ownership mismatch. Check file ownership and permissions.", "Possible cause — Insufficient runner access. Review the runner's expected access."]),
    (r"^Error: DATABASE_URL is not set$", "The application reports a missing DATABASE_URL.",
     ["Possible cause — Missing job configuration. Check whether the job references DATABASE_URL.",
      "Possible cause — Unavailable environment secret. Verify that the selected environment exposes the secret without printing it.",
      "Possible cause — Incorrect variable mapping. Check the variable mapping in the application step."]),
    (r"^Error: Cannot find module ", "Node could not resolve a module.",
     ["Possible cause — Incorrect import path. Check the module name and path.", "Possible cause — Dependency mismatch. Compare installed dependencies with the lockfile.",
      "Possible cause — Development dependency omitted. Check whether the build omitted development dependencies."]),
    (r"^error: deployment .* exceeded its progress deadline$", "Deployment exceeded its rollout deadline.",
     ["Possible cause — Scheduling delay. Review rollout events.", "Possible cause — Failing readiness probe. Check readiness probe failures.", "Possible cause — Image pull failure. Inspect image pull status."]),
]
UNKNOWN = ("No recognized failure found. The cause is unknown.",
           ["Locate the first failed step.", "Inspect its original logs locally.",
            "Check whether the runner stopped before emitting an error."])


def diagnose(lines):
    for raw in lines:
        line = sanitize(raw)
        for pattern, issue, steps in RULES:
            if re.search(pattern, line.strip()):
                return issue, steps
    return UNKNOWN
