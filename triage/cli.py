import argparse
import json

from .analyzer import review
from .collector import collect
from .reporter import send_to_slack


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log")
    parser.add_argument("--ai", action="store_true")
    parser.add_argument("--slack", action="store_true")
    args = parser.parse_args()
    with open(args.log, errors="replace") as stream:
        report = review(collect(stream), args.ai)
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if args.slack:
        send_to_slack(report)


if __name__ == "__main__":
    main()
