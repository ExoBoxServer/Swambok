# Troubleshooting

## SAM Diagnostic

Run:

```powershell
Q:\ctg_scanner\venv\Scripts\python.exe -m app diagnose-sam
```

Diagnostic reports are written to:

```text
Q:\ctg_scanner\reports\diagnostics
```

Exit codes:

- `0`: API validated
- `1`: configuration failure
- `2`: authentication or account access failure
- `3`: endpoint or routing failure
- `4`: query validation failure
- `5`: SAM service failure
- `6`: network or TLS failure

## Blank 404

If diagnostics show:

```text
classification=blank_gateway_404
status_code=404
body_length=0
content_type=
```

do not treat it as no data. This means the request did not produce a structured SAM API response.

## Key Rotation

If a key was ever printed, copied in a URL, pasted into a ticket, or shown in terminal output, revoke/regenerate it before production.
