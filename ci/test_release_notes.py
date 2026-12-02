from pathlib import Path
import unittest

from release_notes import release_notes


class ReleaseNotesTests(unittest.TestCase):
    def test_selects_exact_version_and_stops_at_next_version(self):
        changelog = (
            "# Changes\n\n## Unreleased\n\nNot yet\n\n"
            "## 0.2.10\n\nLater release\n\n"
            "## 0.2.1\n\nFirst paragraph\n\n### Details\n\nSecond paragraph\n\n"
            "## 0.2.0\n\nEarlier release\n"
        )
        self.assertEqual(
            release_notes(changelog, "0.2.1"),
            "First paragraph\n\n### Details\n\nSecond paragraph",
        )

    def test_rejects_missing_empty_and_duplicate_release_entries(self):
        for document in (
            "## 0.2.10\n\nDifferent release\n",
            "## 0.2.1\n\n## 0.2.0\n\nEarlier release\n",
            "## 0.2.1\n\nFirst\n\n## 0.2.1\n\nSecond\n",
        ):
            with self.subTest(document=document), self.assertRaisesRegex(
                ValueError, "one nonempty changelog entry"
            ):
                release_notes(document, "0.2.1")

    def test_released_versions_have_notes(self):
        path = Path(__file__).resolve().parents[1] / "CHANGELOG.md"
        changelog = path.read_text(encoding="utf-8")
        for version, phrase in (
            ("0.2.1", "UTF-8 byte-order mark"),
            ("0.2.0", "ScopePolicy.from_json"),
            ("0.1.0", "IPv4 and IPv6"),
        ):
            with self.subTest(version=version):
                self.assertIn(phrase, release_notes(changelog, version))
