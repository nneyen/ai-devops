"""Extract known failure types locally. Only fixed descriptions leave the runner."""
import argparse
import json
import os
import re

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
    for line in lines:
        for pattern, issue, steps in RULES:
            if re.search(pattern, line.strip()):
                return issue, steps
    return UNKNOWN


def review(lines, ai=False):
    issue, steps = diagnose(lines)
    report = dict(issue=issue, remediation=steps, source="local")
    if not ai or issue == UNKNOWN[0]:
        return report
    try:
        from openai import OpenAI
        response = OpenAI(timeout=20, max_retries=0).chat.completions.create(
            model=os.getenv("TRIAGE_MODEL", "gpt-4o"),
            messages=[
                {"role": "system", "content": (
                    "Return JSON with one key remediation containing 3 to 5 distinct, "
                    "short, read-only diagnostic checks for a developer. No commands, "
                    "changes, secret values or assumptions about the underlying cause.")},
                {"role": "user", "content": issue},
            ], response_format={"type": "json_object"})
        checks = json.loads(response.choices[0].message.content)["remediation"]
        if (isinstance(checks, list) and 3 <= len(checks) <= 5
                and all(isinstance(s, str) and s.strip() and len(s) <= 220 for s in checks)
                and len(set(checks)) == len(checks)):
            return dict(issue=issue, remediation=checks, source="AI suggestions")
    except Exception:
        # Do not forward provider errors or credentials to CI or Slack.
        pass
    report["source"] = "local fallback after unavailable or invalid AI response"
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument("--ai", action="store_true")
    parser.add_argument("--slack", action="store_true")
    args = parser.parse_args()
    with open(args.log, errors="replace") as stream:
        report = review(stream, args.ai)
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if args.slack:
        import requests
        body = report["issue"] + " (" + report["source"] + ")"
        for i, step in enumerate(report["remediation"], 1):
            body += f"\n{i}. {step}"
        if os.getenv("GITHUB_RUN_ID"):
            body += f"\nhttps://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
        try:
            response = requests.post(os.environ["SLACK_WEBHOOK"], timeout=10,
                                     allow_redirects=False, json={"blocks": [
                                         {"type": "section", "text": {"type": "plain_text", "text": body}}]})
            if response.status_code != 200:
                raise SystemExit("Slack delivery failed")
        except (KeyError, requests.RequestException):
            raise SystemExit("Slack delivery failed") from None


if __name__ == "__main__":
    main()
