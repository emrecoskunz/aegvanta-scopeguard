"""Command-line interface: local policy evaluation only."""
import argparse
import json
from pathlib import Path
from . import ScopePolicy


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate policy key')
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description='Evaluate a literal IP against a local CIDR policy; no network access.')
    parser.add_argument('--policy', type=Path, required=True, help='JSON policy file with allow/deny lists')
    parser.add_argument('target', help='Literal IPv4 or IPv6 address')
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.policy.read_text(encoding='utf-8'), object_pairs_hook=_unique_object)
        if not isinstance(data, dict) or set(data) - {'allow', 'deny'}:
            raise ValueError('Policy must contain only allow/deny lists')
        if any(not isinstance(value, list) for value in data.values()):
            raise ValueError('Policy values must be lists')
        decision = ScopePolicy(**data).evaluate(args.target)
    except (OSError, ValueError, TypeError):
        print(json.dumps({'permitted': False, 'reason': 'invalid_policy'}))
        return 2
    print(json.dumps({'permitted': decision.permitted, 'reason': decision.reason}))
    return 0 if decision.permitted else 1


if __name__ == '__main__':
    raise SystemExit(main())
