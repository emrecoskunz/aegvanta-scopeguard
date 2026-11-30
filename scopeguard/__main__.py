"""Command-line interface: local policy evaluation only."""
import argparse
import json
from pathlib import Path
from . import ScopePolicy



def main(argv=None):
    parser = argparse.ArgumentParser(description='Evaluate a literal IP against a local CIDR policy; no network access.')
    parser.add_argument('--policy', type=Path, required=True, help='JSON policy file with allow/deny lists')
    parser.add_argument('target', help='Literal IPv4 or IPv6 address')
    args = parser.parse_args(argv)
    try:
        decision = ScopePolicy.from_json(args.policy.read_text(encoding='utf-8')).evaluate(args.target)
    except (OSError, ValueError, TypeError):
        print(json.dumps({'permitted': False, 'reason': 'invalid_policy'}))
        return 2
    print(json.dumps({'permitted': decision.permitted, 'reason': decision.reason}))
    return 0 if decision.permitted else 1


if __name__ == '__main__':
    raise SystemExit(main())
