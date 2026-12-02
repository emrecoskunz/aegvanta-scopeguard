# Contributing

Open an issue describing the problem and expected behavior. Use synthetic addresses and minimal examples. Add tests for changes, run `python -m unittest discover -s tests -v`, and explain security implications. Keep runtime networking outside this library. Avoid bulk automated or cosmetic changes.

The package CI jobs use wheel hashes for their build and release tools. When updating either requirements file in `ci/`, resolve and test it on Ubuntu x86_64 with Python 3.12. Check the wheel SHA-256 values against PyPI and keep the setuptools version in the build lock aligned with `pyproject.toml`. Install with `--require-hashes --only-binary=:all:`, then run `python -m build --no-isolation`. For the release lock, also run `python -m twine check dist/*`.
