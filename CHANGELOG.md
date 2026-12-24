# Changelog

## Unreleased

- Treat repeated UTF-8 byte-order marks in the sign-in example's policy file as an error, matching the library and CLI.
- Include the example policy, schema, sign-in script, synthetic CSV and guide in the source distribution so the bundled tests run after extraction.
- Reject malformed sign-in CSV rows with an error instead of returning partial counts.
- Verify the build tools against their recorded wheel hashes in CI. A rebuild from the same Git commit and build environment produces reproducible wheel and source archive bytes.

## 0.2.1

- Accept a leading UTF-8 byte-order mark in JSON policy text and files, including files written by Windows PowerShell 5.1. Invalid policies still fail closed.
- Add an offline example to [review IP policy outcomes in sign-in CSV exports](https://github.com/emrecoskunz/aegvanta-scopeguard/blob/v0.2.1/docs/signin-report.md). The example uses the same scope policy as the library and command-line tool.

## 0.2.0

- Add `ScopePolicy.from_json()` so Python applications and the command line use the same validation for `allow` and `deny` lists. Duplicate keys, unknown keys and malformed network rules are rejected.
- Add the `scopeguard` console command and a [JSON Schema](https://github.com/emrecoskunz/aegvanta-scopeguard/blob/v0.2.0/examples/policy.schema.json) for policy files. The `python -m scopeguard` entry point is still supported.

## 0.1.0

- Introduce an offline library and command-line module for checking literal IPv4 and IPv6 addresses against explicit allow and deny networks. Deny rules take precedence and the absence of an allow match defaults to denial.
- The result expresses an address-policy match. The calling application remains responsible for authorization and enforcement.
