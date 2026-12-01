import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from scopeguard import ScopePolicy


class DecisionTests(unittest.TestCase):
    def test_policy_is_immutable(self):
        rules = ['192.0.2.0/24']
        policy = ScopePolicy(allow=rules)
        rules.clear()
        self.assertTrue(policy.permits('192.0.2.1'))
        with self.assertRaises(FrozenInstanceError):
            policy.allow = ()

    def test_reasons(self):
        policy = ScopePolicy(allow=['192.0.2.0/24'], deny=['192.0.2.10/32'])
        self.assertEqual(policy.evaluate('192.0.2.1').reason, 'explicit_allow')
        self.assertEqual(policy.evaluate('192.0.2.10').reason, 'explicit_deny')
        self.assertEqual(policy.evaluate('2001:db8::1').reason, 'no_matching_allow')
        self.assertEqual(policy.evaluate('example.com').reason, 'invalid_target')

    def test_invalid_rule_type(self):
        for value in ('192.0.2.0/24', [5], ['192.0.2.1'], ['::ffff:192.0.2.0/120']):
            with self.subTest(value=value), self.assertRaises(ValueError):
                ScopePolicy(allow=value)

    def test_cross_family(self):
        policy = ScopePolicy(allow=['2001:db8::/32'], deny=['192.0.2.0/24'])
        self.assertTrue(policy.permits('2001:db8::1'))
        self.assertFalse(policy.permits('192.0.2.1'))


class CliTests(unittest.TestCase):
    def run_policy(self, content, target):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'policy.json'
            path.write_text(content, encoding='utf-8')
            process = subprocess.run([sys.executable, '-m', 'scopeguard', '--policy', str(path), target], capture_output=True, text=True, check=False)
        return process.returncode, json.loads(process.stdout)

    def test_allow(self):
        status, result = self.run_policy('{"allow":["192.0.2.0/24"]}', '192.0.2.1')
        self.assertEqual(status, 0)
        self.assertTrue(result['permitted'])

    def test_deny(self):
        status, result = self.run_policy('{}', '192.0.2.1')
        self.assertEqual(status, 1)
        self.assertFalse(result['permitted'])

    def test_utf8_policy_signature(self):
        content = '\ufeff{"allow":["192.0.2.0/24"],"deny":["192.0.2.10/32"]}'
        self.assertEqual(self.run_policy(content, '192.0.2.1'),
                         (0, {'permitted': True, 'reason': 'explicit_allow'}))
        self.assertEqual(self.run_policy(content, '192.0.2.10'),
                         (1, {'permitted': False, 'reason': 'explicit_deny'}))

    def test_invalid_policy(self):
        for content in ('not JSON', '{"allow":[],"allow":["0.0.0.0/0"]}', '{"allow":"0.0.0.0/0"}', '{"unknown":[]}', '{"allow":["192.0.2.1/24"]}'):
            with self.subTest(content=content):
                status, result = self.run_policy(content, '192.0.2.1')
                self.assertEqual(status, 2)
                self.assertEqual(result, {'permitted': False, 'reason': 'invalid_policy'})

    def test_invalid_target(self):
        status, result = self.run_policy('{"allow":["0.0.0.0/0"]}', 'example.com')
        self.assertEqual(status, 1)
        self.assertFalse(result['permitted'])
