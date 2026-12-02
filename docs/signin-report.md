# Review sign-in IP addresses offline

If a sign-in report has an `IPAddress` column, you can summarize which rows match your local CIDR policy without sending the report anywhere. The example reads one row at a time. Its output contains counts by policy reason. Each row represents one event, so repeated addresses count more than once. Microsoft Graph describes the sign-in IP as the client's IP address. [Microsoft Graph signIn](https://learn.microsoft.com/en-us/graph/api/resources/signin?view=graph-rest-1.0)

Use a checkout of this repository for the example script. Install the released library into your Python environment.

```sh
python -m pip install aegvanta-scopeguard==0.2.0
```

Save the following policy as `policy.json`.

```json
{"allow":["192.0.2.0/24","2001:db8::/32"],"deny":["192.0.2.10/32"]}
```

Save these synthetic rows as `signin.csv`.

```csv
IPAddress,AppDisplayName
192.0.2.1,Example
192.0.2.10,Example
2001:db8::1,Example
198.51.100.5,Example
,Example
```

```sh
python examples/summarize_signins.py policy.json signin.csv
```

Expected output:

```json
{"explicit_allow": 2, "explicit_deny": 1, "invalid_target": 1, "no_matching_allow": 1}
```

The script accepts UTF-8 CSVs with or without a byte-order mark. A blank address field or a hostname counts as `invalid_target`. A missing or duplicate `IPAddress` column, a malformed quoted field, a row with a different number of fields than the header, unreadable input, or invalid policy stops the example with exit code 2 and prints no partial counts. Quoted commas and line breaks in fields are supported. Blank lines are skipped. A valid header with no event rows produces `{}`.

To review a previously exported Microsoft 365 report, pass that CSV in place of `signin.csv`. The sign-in report script produces the required column. No tenant connection is needed for this review. Treat the original export as sensitive. The counts describe matches against the policy you supplied. They do not establish user identity, authorization, or malicious activity. [Sign-in report exporter](https://github.com/emrecoskunz/Microsoft365-PowerShell-Reports/blob/e5b8af4b3d1392987cb47f70bf288e5fd432cd67/When-was-the-last-time-the-user-logged-in.ps1)
