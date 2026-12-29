import json
import os

from .classifier import UNKNOWN, diagnose
from .validator import validate_order


def rank(issue, steps):
    from openai import OpenAI

    response = OpenAI(timeout=20, max_retries=0).chat.completions.create(
        model=os.getenv("TRIAGE_MODEL", "gpt-4o"),
        messages=[
            {"role": "system", "content": (
                'Return JSON {"order":[0,1,2]} ranking all supplied checks by '
                'diagnostic value, most useful first. Use each zero-based index once.')},
            {"role": "user", "content": json.dumps({"issue": issue, "checks": steps})},
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )
    return validate_order(response.choices[0].message.content, len(steps))


def review(lines, ai=False, saved_order=None):
    issue, steps = diagnose(lines)
    report = dict(issue=issue, remediation=list(steps), source="local")
    if issue == UNKNOWN[0]:
        return report
    if saved_order:
        order = validate_order(saved_order, len(steps))
        report.update(remediation=[steps[i] for i in order], source="AI ranked")
    elif ai:
        try:
            order = rank(issue, steps)
        except Exception:
            # Provider errors may contain request or credential details.
            report["source"] = "local fallback"
        else:
            report.update(remediation=[steps[i] for i in order], source="AI ranked")
            report["order"] = order
    return report
