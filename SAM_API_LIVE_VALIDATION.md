# SAM API Live Validation

Date: 2026-07-16 local / 2026-07-17 UTC

## Automated Tests

```text
25 passed
```

## Configured Endpoint Validation

```text
command: Q:\ctg_scanner\venv\Scripts\python.exe -m app validate-api
result: SAM API key accepted and endpoint returned an API-level response.
```

## Bounded CTG Live Test

Request shape:

```text
endpoint=https://api.sam.gov/prod/opportunities/v2/search
NAICS=541511
limit=1
lookback=2 days
```

Result:

```text
HTTP=200
Content-Type=application/json
classification=ok_records
JSON keys=limit, links, offset, opportunitiesData, totalRecords
opportunitiesData=list
records=1
```

## Bounded Multi-Page Test

```text
NAICS=541511
lookback=2 days
page size=1
max records=2
status=success
requests=2
records=2
offset pagination confirmed=true
```

## Complete Bounded CTG Profile Scan

```text
scan_run_id=1
days_back=2
max_results_per_query=1
total_queries=13
failed_queries=0
total_records=13
unique_opportunities=1
new_count=1
changed_count=0
request_count=13
status=success
report_dir=Q:\ctg_scanner\reports\2026\07\2026-07-16_191758
```

## Duplicate Scan

```text
scan_run_id=2
days_back=2
max_results_per_query=1
total_queries=13
failed_queries=0
total_records=13
unique_opportunities=1
new_count=0
changed_count=0
request_count=13
status=success
report_dir=Q:\ctg_scanner\reports\2026\07\2026-07-16_193255
```

## Report And Dashboard Validation

Latest report files:

```text
Q:\ctg_scanner\reports\2026\07\2026-07-16_193255\ctg_opportunity_report.html
Q:\ctg_scanner\reports\2026\07\2026-07-16_193255\ctg_opportunity_report.json
Q:\ctg_scanner\reports\2026\07\2026-07-16_193255\ctg_opportunity_report.csv
```

Dashboard validation:

```text
/healthz        HTTP 200
/               HTTP 200
/opportunities  HTTP 200
/reports        HTTP 200
/scans          HTTP 200
/configuration  HTTP 200
```

No prepared request URL or API key was printed in validation output.
