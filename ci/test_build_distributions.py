import io
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
import unittest

from build_distributions import normalize_sdist


EPOCH = 1796000000


def fixture(source, names, mtime):
    with tarfile.open(source, "w:gz", format=tarfile.PAX_FORMAT) as archive:
        for name in names:
            member = tarfile.TarInfo(name)
            member.mtime = mtime
            member.uid = mtime
            if name.endswith("/"):
                member.type = tarfile.DIRTYPE
                member.mode = 0o755
                archive.addfile(member)
            else:
                content = name.encode()
                member.size = len(content)
                member.mode = 0o640
                archive.addfile(member, io.BytesIO(content))


class SourceArchiveTests(unittest.TestCase):
    def test_reproducible_order_metadata_and_contents(self):
        names = ["project/", "project/å.py", "project/PKG-INFO"]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for index, order in enumerate((names, reversed(names))):
                source = root / f"input-{index}.tar.gz"
                fixture(source, order, EPOCH + index + 1)
                normalize_sdist(source, root / f"output-{index}.tar.gz", EPOCH)
            output = root / "output-0.tar.gz"
            data = output.read_bytes()
            self.assertEqual(data, (root / "output-1.tar.gz").read_bytes())
            self.assertEqual(int.from_bytes(data[4:8], "little"), EPOCH)
            with tarfile.open(output, "r:gz") as archive:
                self.assertEqual(
                    archive.getnames(), sorted(name.rstrip("/") for name in names)
                )
                for member in archive.getmembers():
                    self.assertEqual(
                        (member.mtime, member.uid, member.gid), (EPOCH, 0, 0)
                    )
                    if member.isfile():
                        self.assertEqual(member.mode, 0o640)
                        with archive.extractfile(member) as content:
                            self.assertEqual(content.read(), member.name.encode())
                    else:
                        self.assertTrue(member.isdir())
                        self.assertEqual(member.mode, 0o755)

    def test_rejects_unexpected_archive_paths(self):
        for names in (["../outside"], ["/outside"], ["a/dup", "a//dup"]):
            with self.subTest(names=names), TemporaryDirectory() as directory:
                root = Path(directory)
                source = root / "input.tar.gz"
                fixture(source, names, EPOCH)
                with self.assertRaisesRegex(
                    ValueError, "Unexpected source archive member"
                ):
                    normalize_sdist(source, root / "output.tar.gz", EPOCH)
