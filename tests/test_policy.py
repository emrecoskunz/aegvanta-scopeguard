import unittest
from scopeguard import ScopePolicy

class ScopeTests(unittest.TestCase):
    def test_empty(self):
        self.assertFalse(ScopePolicy().permits('192.0.2.1'))
    def test_allowed(self):
        self.assertTrue(ScopePolicy(allow=['192.0.2.0/24']).permits('192.0.2.1'))
    def test_outside(self):
        self.assertFalse(ScopePolicy(allow=['192.0.2.0/24']).permits('198.51.100.1'))
    def test_deny_precedence(self):
        self.assertFalse(ScopePolicy(allow=['192.0.2.0/24'], deny=['192.0.2.1/32']).permits('192.0.2.1'))
    def test_hostname(self):
        self.assertFalse(ScopePolicy(allow=['0.0.0.0/0']).permits('example.com'))
    def test_invalid(self):
        self.assertFalse(ScopePolicy().permits('bad'))
    def test_ipv6(self):
        self.assertTrue(ScopePolicy(allow=['2001:db8::/32']).permits('2001:db8::1'))
    def test_mapped(self):
        self.assertFalse(ScopePolicy(allow=['::/0']).permits('::ffff:192.0.2.1'))
    def test_zone(self):
        self.assertFalse(ScopePolicy(allow=['fe80::/10']).permits('fe80::1%eth0'))
    def test_invalid_policy(self):
        with self.assertRaises(ValueError):
            ScopePolicy(allow=['192.0.2.1/24'])
