"""Print the changelog entry for a specific ScopeGuard release."""

import argparse
from pathlib import Path
import re


def release_notes(changelog, version):
    matching = []
    for section in re.split(r"^## ", changelog, flags=re.MULTILINE)[1:]:
        heading, _, body = section.partition("\n")
        if heading.rstrip() == version:
            matching.append(body.strip())
    if len(matching) != 1 or not matching[0]:
        raise ValueError(f"Expected one nonempty changelog entry for {version}")
    return matching[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    args = parser.parse_args()
    try:
        changelog = Path(__file__).resolve().parents[1] / "CHANGELOG.md"
        print(release_notes(changelog.read_text(encoding="utf-8"), args.version))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
