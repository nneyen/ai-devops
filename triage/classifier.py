import re

from .sanitizer import sanitize

RULES = [
    (r"^AssertionError(?::|$)", "A test assertion failed.",
     ["Compare the expected and actual results locally.",
      "Check the fixture and input data for the failing case.",
      "Review recent changes to the behavior under test."]),
    (r"^ModuleNotFoundError: No module named ", "Python could not locate an imported module.",
     ["Check the module spelling and package path.",
      "Check whether CI installed the test dependencies.",
      "Compare the CI interpreter and working directory with the local run."]),
    (r"^ImportError: cannot import name ", "Python could not import a requested name.",
     ["Check the exported name in the target module.",
      "Compare dependency versions with the lockfile.",
      "Inspect the traceback locally for a circular import."]),
    (r"^(?:Syntax|Indentation|Tab)Error:", "Python could not parse a source file.",
     ["Inspect the indicated source line and the preceding line.",
      "Check indentation and unmatched delimiters.",
      "Compare the CI Python version with the syntax used."]),
    (r"^FileNotFoundError: ", "A required file or directory was missing.",
     ["Check the working directory.", "Check the spelling and case of the path.",
      "Verify that the preceding step produced the expected file."]),
    (r"^PermissionError: ", "Python reported a permission error.",
     ["Identify the denied operation in the local traceback.",
      "Check file ownership and permissions.", "Review the runner's expected access."]),
    (r"^Error: DATABASE_URL is not set$", "The application reports a missing DATABASE_URL.",
     ["Check whether the job references DATABASE_URL.",
      "Verify that the selected environment exposes the secret without printing it.",
      "Check the variable mapping in the application step."]),
    (r"^Error: Cannot find module ", "Node could not resolve a module.",
     ["Check the module name and path.", "Compare installed dependencies with the lockfile.",
      "Check whether the build omitted development dependencies."]),
    (r"^error: deployment .* exceeded its progress deadline$", "Deployment exceeded its rollout deadline.",
     ["Review rollout events.", "Check readiness probe failures.", "Inspect image pull status."]),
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
