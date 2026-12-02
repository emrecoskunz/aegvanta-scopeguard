# Publishing

GitHub prereleases are built and tested before creating a new versioned release. Existing releases are not replaced. Check the GitHub Actions run and release assets before announcing a release.

When updating the package version, add one `## X.Y.Z` section to [CHANGELOG.md](../CHANGELOG.md) that matches the version in `pyproject.toml`. Summarize the changes and their impact on upgrades. The GitHub workflow uses this section as the prerelease notes. A missing, empty or duplicate section stops release creation. Push the corrected changelog to trigger a new run with the current version.

The workflow creates the version tag at the build commit and verifies its target before uploading assets. A mismatch at that check stops publication. Coordinate any manual tag changes with the release workflow.

When publication leaves only the tag, rerun the original workflow job to use the same commit. An unpublished release draft stops the job and stays available for maintainer review. Verify the draft's tag and asset checksums before deciding how to finish the release.

## PyPI (manual, Trusted Publishing)

The manual workflow `publish-pypi.yml` builds, tests, validates, and uploads distributions using short-lived OIDC credentials. It does not run automatically on push.

A maintainer must first create or sign in to a PyPI account, configure a pending Trusted Publisher for the package if the name is available, and enable the GitHub `pypi` environment with a main-only deployment restriction and required review where supported.

- PyPI project: aegvanta-scopeguard
- GitHub owner: emrecoskunz
- Repository: aegvanta-scopeguard
- Workflow: publish-pypi.yml
- Environment: pypi

Then run **Publish package to PyPI** from the repository Actions tab on main. Confirm the package and version on PyPI before documenting installation from the registry. Never upload API tokens to the repository.

Official instructions: https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/

## Adoption

Use real public package statistics, external issues and accepted external contributions to assess adoption. Do not generate synthetic download traffic or seek reciprocal stars, trivial PRs, or artificial dependencies. A release alone does not demonstrate adoption.
