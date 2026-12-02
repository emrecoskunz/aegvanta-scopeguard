import csv
import tempfile
import unittest
from pathlib import Path

from examples.summarize_signins import summarize


class SigninExampleTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.policy = Path(directory.name, "policy.json")
        self.policy.write_text('{"allow":["192.0.2.0/24"],"deny":["192.0.2.10/32"]}')
        self.report = Path(directory.name, "report.csv")

    def test_counts_rows_and_reads_utf8_bom(self):
        self.report.write_text(
            "IPAddress,AppDisplayName\n"
            "192.0.2.1,Example\n192.0.2.1,Example\n192.0.2.10,Example\n"
            "198.51.100.7,Example\n,Example\n",
            encoding="utf-8-sig",
        )
        self.assertEqual(summarize(self.policy, self.report), {
            "explicit_allow": 2, "explicit_deny": 1, "no_matching_allow": 1, "invalid_target": 1,
        })

    def test_requires_one_address_column(self):
        for header in ("", "Name", "IPAddress,IPAddress"):
            with self.subTest(header=header):
                self.report.write_text(header)
                with self.assertRaisesRegex(ValueError, "IPAddress"):
                    summarize(self.policy, self.report)

    def test_rejects_malformed_or_incomplete_rows(self):
        for row, error in (
            ("192.0.2.1\n", ValueError),
            ("192.0.2.1,Example,unexpected\n", ValueError),
            ('192.0.2.1,"Unfinished\n192.0.2.10,Hidden row\n', csv.Error),
        ):
            with self.subTest(row=row):
                self.report.write_text("IPAddress,AppDisplayName\n" + row, encoding="utf-8")
                with self.assertRaises(error):
                    summarize(self.policy, self.report)

    def test_preserves_quoted_multiline_fields_and_blank_addresses(self):
        self.report.write_text(
            'AppDisplayName,IPAddress\n"One,\nTwo",192.0.2.1\n\n"",\n',
            encoding="utf-8-sig",
        )
        self.assertEqual(
            summarize(self.policy, self.report), {"explicit_allow": 1, "invalid_target": 1}
        )
