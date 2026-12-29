import os


def send_to_slack(report):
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


def write_summary(report, target, stream):
    title = {"unit": "Unit tests", "demo": "Demo application", "practice": "Practice case"}[target]
    print(f"## {title} failed\n", file=stream)
    print(report["issue"], file=stream)
    print("\n### Suggested checks\n", file=stream)
    for index, step in enumerate(report["remediation"], 1):
        print(f"{index}. {step}", file=stream)
    print(f"\nSource — {report['source']}. The first recognized symptom may be secondary.", file=stream)
