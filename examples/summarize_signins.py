"""Count policy outcomes in an exported sign-in CSV without printing row data."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from scopeguard import ScopePolicy


def summarize(policy_path: Path, report_path: Path) -> dict[str, int]:
    policy = ScopePolicy.from_json(policy_path.read_text(encoding="utf-8-sig"))
    with report_path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        if not rows.fieldnames or rows.fieldnames.count("IPAddress") != 1:
            raise ValueError("Expected one IPAddress column in the report")
        return dict(Counter(policy.evaluate(row["IPAddress"]).reason for row in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("policy", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        counts = summarize(args.policy, args.report)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"Unable to read the policy or CSV: {exc}\n")
    print(json.dumps(counts, sort_keys=True))
