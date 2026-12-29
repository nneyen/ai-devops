import argparse
import json
import os

from .analyzer import review
from .collector import collect
from .reporter import send_to_slack, write_summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument("--ai", action="store_true")
    delivery = parser.add_mutually_exclusive_group()
    delivery.add_argument("--slack", action="store_true")
    delivery.add_argument("--practice-slack", action="store_true")
    parser.add_argument("--summary", choices=["unit", "demo", "practice"])
    args = parser.parse_args()
    with open(args.log, errors="replace") as stream:
        saved = os.getenv("PRACTICE_ORDER") if args.practice_slack else None
        report = review(collect(stream), args.ai, saved)
    order = report.pop("order", None)
    if args.summary == "practice" and os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            if order:
                print("order=" + json.dumps({"order": order}), file=output)
            print("source=" + report["source"], file=output)
    if args.practice_slack and not saved and os.getenv("PRACTICE_SOURCE") == "local fallback":
        report["source"] = "local fallback"
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if args.summary:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as output:
            write_summary(report, args.summary, output)
    if args.slack or args.practice_slack:
        send_to_slack(report, practice=args.practice_slack)


if __name__ == "__main__":
    main()
