# SAM API Root-Cause Report

Date: 2026-07-16 local / 2026-07-17 UTC

## Summary

The CTG SAM failure was caused by the CTG fork drifting away from the proven Dahlerhouse request transport and by allowing process environment values to override `Q:\ctg_scanner\.env`.

The CTG normal scan path now matches the known-working transport:

```text
https://api.sam.gov/prod/opportunities/v2/search
```

with:

```text
api_key
limit
offset
postedFrom
postedTo
naicsCode
active=true
```

The CTG API key in `Q:\ctg_scanner\.env` now validates from Python through the CTG adapter.

## Evidence

Bounded one-NAICS live test:

```text
NAICS: 541511
limit: 1
lookback: 2 days
HTTP: 200
Content-Type: application/json
JSON: valid
opportunitiesData: list
records: 1
```

Bounded multi-page live test:

```text
NAICS: 541511
lookback: 2 days
page size: 1
max records: 2
requests: 2
records: 2
offset pagination: confirmed
```

Complete bounded CTG profile scan:

```text
total_queries: 13
failed_queries: 0
request_count: 13
status: success
```

Duplicate scan:

```text
total_queries: 13
failed_queries: 0
new_count: 0
changed_count: 0
status: success
```

## Root Cause

The repaired root cause is transport drift plus non-authoritative `.env` loading. CTG now reads the CTG-specific key from `Q:\ctg_scanner\.env`, uses the Dahlerhouse `/prod` route, and sends the Dahlerhouse parameter names.

Endpoint auto-discovery and alternate-route behavior are not used by normal scans or `validate-api`. They remain available only through the separate `diagnose-sam` troubleshooting command.

## Production Decision

No production promotion occurred.

No scheduled task was installed.

No email configuration was changed.

`Q:\ctg_scanner` remains the canonical staging tree for this repair pass.
