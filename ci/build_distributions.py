"""Build the ScopeGuard wheel and source distribution using a Git checkout."""

import argparse
import gzip
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


def normalize_sdist(source, destination, epoch):
    """Copy a setuptools source archive with stable metadata and member ordering."""
    with (
        tarfile.open(source, "r:gz") as original,
        destination.open("xb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=epoch) as compressed,
        tarfile.open(
            fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT
        ) as result,
    ):
        names = set()
        for member in sorted(original.getmembers(), key=lambda item: item.name):
            path = PurePosixPath(member.name)
            if (
                not path.parts
                or path.is_absolute()
                or ".." in path.parts
                or "\\" in member.name
                or path in names
                or not (member.isdir() or member.isfile())
            ):
                raise ValueError(f"Unexpected source archive member: {member.name!r}")
            names.add(path)
            entry = tarfile.TarInfo(member.name)
            entry.type = tarfile.DIRTYPE if member.isdir() else tarfile.REGTYPE
            entry.mode = member.mode
            entry.mtime = epoch
            if member.isfile():
                entry.size = member.size
                with original.extractfile(member) as content:
                    result.addfile(entry, content)
            else:
                result.addfile(entry)


def build(root, outdir):
    epoch = subprocess.check_output(
        ["git", "show", "-s", "--format=%ct", "HEAD"], cwd=root, text=True
    ).strip()
    if (
        not epoch.isascii()
        or not epoch.isdecimal()
        or not 315532800 <= int(epoch) < 2**32
    ):
        raise ValueError("Git HEAD timestamp is outside the wheel and gzip range")
    outdir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(
        prefix=".build-distributions-", dir=outdir.parent
    ) as temporary:
        staging = Path(temporary) / "dist"
        subprocess.run(
            [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(staging)],
            cwd=root,
            env={**os.environ, "SOURCE_DATE_EPOCH": epoch},
            check=True,
        )
        wheels, sources = list(staging.glob("*.whl")), list(staging.glob("*.tar.gz"))
        if len(wheels) != 1 or len(sources) != 1:
            raise ValueError("Expected one wheel and one source distribution")
        wheel, sdist = wheels[0], sources[0]
        normalized = Path(temporary) / sdist.name
        normalize_sdist(sdist, normalized, int(epoch))
        outdir.mkdir(exist_ok=True)
        for artifact in (wheel, normalized):
            artifact.replace(outdir / artifact.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, default=Path("dist"))
    args = parser.parse_args()
    try:
        build(Path(__file__).resolve().parents[1], args.outdir.resolve())
    except (
        OSError,
        ValueError,
        tarfile.TarError,
        subprocess.CalledProcessError,
    ) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
