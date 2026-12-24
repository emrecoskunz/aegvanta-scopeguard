import io
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from build_distributions import normalize_sdist


EPOCH = 1796000000
ROOT = Path(__file__).resolve().parents[1]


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
    def test_build_includes_offline_examples_but_not_local_exports(self):
        with TemporaryDirectory() as directory:
            checkout = Path(directory) / "source"
            subprocess.run(
                ["git", "clone", "--quiet", "--no-hardlinks", str(ROOT), str(checkout)],
                check=True,
                capture_output=True,
            )
            for name in ("pyproject.toml", "ci/build_distributions.py", "MANIFEST.in"):
                shutil.copyfile(ROOT / name, checkout / name)
            (checkout / "scopeguard-leftover").mkdir()
            (checkout / "examples" / "local-export.csv").write_text("IPAddress\n")
            result = subprocess.run(
                [sys.executable, "ci/build_distributions.py"],
                cwd=checkout,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            (wheel,) = (checkout / "dist").glob("*.whl")
            (sdist,) = (checkout / "dist").glob("*.tar.gz")
            with ZipFile(wheel) as archive:
                (name,) = (
                    name
                    for name in archive.namelist()
                    if name.endswith("/top_level.txt")
                )
                self.assertEqual(
                    archive.read(name).decode("utf-8").splitlines(), ["scopeguard"]
                )
            with tarfile.open(sdist, "r:gz") as archive:
                files = {
                    member.name.split("/", 1)[-1]
                    for member in archive.getmembers()
                    if member.isfile()
                }
                self.assertIn("docs/signin-report.md", files)
                self.assertEqual(
                    {name for name in files if name.startswith("examples/")},
                    {
                        "examples/__init__.py",
                        "examples/policy.json",
                        "examples/policy.schema.json",
                        "examples/signin.csv",
                        "examples/summarize_signins.py",
                    },
                )
                (entry,) = (
                    member
                    for member in archive.getmembers()
                    if member.name.endswith("/top_level.txt")
                )
                with archive.extractfile(entry) as source:
                    self.assertEqual(
                        source.read().decode("utf-8").splitlines(), ["scopeguard"]
                    )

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
