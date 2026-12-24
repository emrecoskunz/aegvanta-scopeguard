# Review sign-in IP addresses offline

If a sign-in report has an `IPAddress` column, you can summarize which rows match your local CIDR policy without sending the report anywhere. The example reads one row at a time. Its output contains counts by policy reason. Each row represents one event, so repeated addresses count more than once. Microsoft Graph describes the sign-in IP as the client's IP address. [Microsoft Graph signIn](https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-1.0)

Use Python 3.10 or later. Open the directory containing `pyproject.toml` in a checkout or unpacked source distribution that includes the `examples` directory. The command uses the local library, [sample policy](../examples/policy.json) and [five synthetic events](../examples/signin.csv). It works offline without a package installation.

```sh
python -m examples.summarize_signins examples/policy.json examples/signin.csv
```

The policy allows two addresses and explicitly denies `192.0.2.10` within the allowed subnet. The address `198.51.100.5` falls outside both allowed ranges. The last row has a blank address.

```json
{"explicit_allow": 2, "explicit_deny": 1, "invalid_target": 1, "no_matching_allow": 1}
```

Save the JSON policy as UTF-8. The example accepts one optional leading byte-order mark, just like the library and CLI. If an editor added a second one, remove it before retrying.

The script accepts UTF-8 CSVs with or without a byte-order mark. A blank address field or a hostname counts as `invalid_target`. A missing or duplicate `IPAddress` column, a malformed quoted field, a row with a different number of fields than the header, unreadable input, or invalid policy stops the example with exit code 2 and prints no partial counts. Quoted commas and line breaks in fields are supported. Blank lines are skipped. A valid header with no event rows produces `{}`.

For a previously exported Microsoft 365 report, replace `examples/policy.json` with the path to your own policy and `examples/signin.csv` with the path to the export. Keep sensitive exports outside the repository. The [sign-in report exporter](https://github.com/emrecoskunz/Microsoft365-PowerShell-Reports/blob/e5b8af4b3d1392987cb47f70bf288e5fd432cd67/When-was-the-last-time-the-user-logged-in.ps1) produces the required column. No tenant connection is needed for this review. The counts describe matches against the policy you supplied. They do not establish user identity, authorization, or malicious activity.
