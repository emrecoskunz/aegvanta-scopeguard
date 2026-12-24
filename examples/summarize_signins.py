"""Count policy outcomes in an exported sign-in CSV without printing row data."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from scopeguard import ScopePolicy


def summarize(policy_path: Path, report_path: Path) -> dict[str, int]:
    # Let the shared policy parser handle the optional UTF-8 signature once.
    policy = ScopePolicy.from_json(policy_path.read_text(encoding="utf-8"))
    counts = Counter()
    with report_path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        header = next(rows, [])
        if header.count("IPAddress") != 1:
            raise ValueError("Expected one IPAddress column in the report")
        address_column = header.index("IPAddress")
        for row in rows:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError("CSV row field count differs from the header")
            counts[policy.evaluate(row[address_column]).reason] += 1
    return dict(counts)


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
