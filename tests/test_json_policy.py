import json
import unittest
from pathlib import Path

from scopeguard import ScopePolicy


class JsonPolicyTests(unittest.TestCase):
    def test_shared_policy_and_example(self):
        text = (Path(__file__).resolve().parents[1] / 'examples' / 'policy.json').read_text(encoding='utf-8')
        data = json.loads(text)
        self.assertEqual(ScopePolicy.from_json(text), ScopePolicy(**data))

    def test_optional_utf8_signature(self):
        text = '{"allow":["192.0.2.0/24"],"deny":["192.0.2.10/32"]}'
        self.assertEqual(ScopePolicy.from_json('\ufeff' + text), ScopePolicy.from_json(text))

    def test_dual_stack_and_deny_precedence(self):
        policy = ScopePolicy.from_json(
            '{"allow":["192.0.2.0/24","2001:db8::/32"],'
            '"deny":["192.0.2.10/32","2001:db8::10/128"]}'
        )
        for target, expected in (
            ('192.0.2.1', 'explicit_allow'),
            ('192.0.2.10', 'explicit_deny'),
            ('2001:db8::1', 'explicit_allow'),
            ('2001:db8::10', 'explicit_deny'),
            ('198.51.100.1', 'no_matching_allow'),
            ('::ffff:192.0.2.1', 'invalid_target'),
            ('example.com', 'invalid_target'),
        ):
            with self.subTest(target=target):
                self.assertEqual(policy.evaluate(target).reason, expected)
                self.assertEqual(policy.permits(target), expected == 'explicit_allow')

    def test_invalid_json_policies(self):
        for text in (
            None, b'{}', '', 'null', '[]', 'NaN', '{"allow":null}',
            '{"allow":"0.0.0.0/0"}', '{"deny":{}}',
            '{"allow":[],"allow":["0.0.0.0/0"]}',
            '{"allow":[],"unexpected":[]}', '{"allow":[true]}',
            '{"allow":[NaN]}', '{"allow":["192.0.2.1/24"]}',
            '{"allow":["::ffff:192.0.2.0/120"]}',
            '\ufeff{"allow":[],"allow":["192.0.2.0/24"]}',
            '\ufeff\ufeff{}', ' \ufeff{}',
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                ScopePolicy.from_json(text)

    def test_excessive_nesting_is_invalid(self):
        text = '[' * 10000 + '0' + ']' * 10000
        with self.assertRaises(ValueError):
            ScopePolicy.from_json(text)

    def test_constructor_rejects_mappings_and_non_iterables(self):
        for rules in ({'0.0.0.0/0': False}, None, 42, True, '0.0.0.0/0'):
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                ScopePolicy(allow=rules)
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                ScopePolicy(deny=rules)

    def test_missing_allow_defaults_to_deny(self):
        for text in ('{}', '{"deny":["192.0.2.0/24"]}'):
            with self.subTest(text=text):
                self.assertFalse(ScopePolicy.from_json(text).permits('198.51.100.1'))
