# Contributing

Open an issue describing the problem and expected behavior. Use synthetic addresses and minimal examples. Add tests for changes, run `python -m unittest discover -s tests -v`, and explain security implications. Keep runtime networking outside this library. Avoid bulk automated or cosmetic changes.

The package CI jobs use wheel hashes for their build and release tools. When updating either requirements file in `ci/`, resolve and test it on Ubuntu x86_64 with Python 3.12. Check the wheel SHA-256 values against PyPI and keep the setuptools version in the build lock aligned with `pyproject.toml`. Install with `--require-hashes --only-binary=:all:`, then run `python ci/build_distributions.py` from a clean Git checkout. For the release lock, also run `python -m twine check dist/*`.

The build command derives archive timestamps from the checked-out commit and normalizes the source archive's member order and ownership. To compare SHA-256 values, use the same commit, checkout file bytes and modes, platform, Python version and locked tools. A pull request merge commit and the final merge commit can have different timestamps. Run `python -m unittest discover -s ci -v` to verify the archive normalization.
