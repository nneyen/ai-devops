import re

from .sanitizer import sanitize

RULES = [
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
