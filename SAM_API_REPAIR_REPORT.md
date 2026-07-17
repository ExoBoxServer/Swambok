# SAM API Repair Report

Date: 2026-07-16 local / 2026-07-17 UTC

## Repairs Completed

- Rebased CTG normal scan transport on `Q:\dahlerhouse\scanner\sam_scanner.py`.
- Set CTG default endpoint to `https://api.sam.gov/prod/opportunities/v2/search`.
- Updated staging `.env`, `.env.example`, and `app/config.py` defaults to the proven endpoint and 30-second Dahlerhouse timeout behavior.
- Made `Q:\ctg_scanner\.env` authoritative for this app process so stale process environment keys do not override the CTG key.
- Restored request parameter names:
  - `api_key`
  - `limit`
  - `offset`
  - `postedFrom`
  - `postedTo`
  - `naicsCode`
  - `active=true`
- Removed optional `ptype` from the normal search parameter builder.
- Retained only conservative transport improvements:
  - pagination
  - timeout handling
  - bounded retries
  - `429 Retry-After` handling
  - secret-safe logging
  - partial query failure reporting
- Kept `diagnose-sam` as a separate troubleshooting command.
- Kept `validate-api` on the single configured endpoint.
- Redacted historical generated artifact query strings that contained unmasked `api_key=` values.

## Validation

```text
pytest: 25 passed
validate-api: passed
one-NAICS live probe: HTTP 200, application/json, valid opportunitiesData
bounded multi-page probe: 2 requests, 2 records
complete bounded CTG profile scan: 13/13 queries successful
duplicate scan: 13/13 queries successful, new_count=0, changed_count=0
database persistence: confirmed
scoring: confirmed, latest score 62
reports: HTML, JSON, CSV written
dashboard: health, overview, opportunities, reports, scans, configuration returned HTTP 200
```

The Windows pytest temp cleanup warning is external to the app and occurs after the passing test result.

## Not Completed

Per repair-pass scope:

- No email configuration.
- No scheduled task installation.
- No promotion to `P:\docker\ctg_scanner`.
- No removal of `Q:\ctg_scanner`.
