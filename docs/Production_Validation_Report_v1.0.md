# Computer_TG Opportunity Intelligence Production Validation Report

Version: 1.0
Date: 2026-07-16 local / 2026-07-17 UTC

## Automated QA

```text
pytest: 25 passed
```

The Windows pytest temporary-directory cleanup warning occurred after successful test completion and did not affect the application.

## SAM.gov

Configured endpoint:

```text
https://api.sam.gov/prod/opportunities/v2/search
```

Validation:

```text
validate-api: passed
bounded multi-page: 2 requests, 2 records, offset pagination confirmed
```

## Production Scan

Initial production scan:

```text
scan_run_id: 1
status: success
exit_code: 0
days_back: 30
total_queries: 13
failed_queries: 0
total_records: 1300
unique_opportunities: 101
new_count: 101
changed_count: 0
request_count: 13
report_dir: P:\docker\ctg_scanner\reports\2026\07\2026-07-16_201944
email: sent
```

Scheduled production scan:

```text
scan_run_id: 2
status: success
exit_code: 0
days_back: 30
total_queries: 13
failed_queries: 0
total_records: 1300
unique_opportunities: 103
new_count: 3
changed_count: 0
request_count: 13
report_dir: P:\docker\ctg_scanner\reports\2026\07\2026-07-16_203601
email: sent
```

The second live SAM run found three additional opportunities because live SAM result sets can shift between runs. Existing opportunities were not duplicated.

## Reports

Latest scheduled-run reports:

```text
P:\docker\ctg_scanner\reports\2026\07\2026-07-16_203601\ctg_opportunity_report.html
P:\docker\ctg_scanner\reports\2026\07\2026-07-16_203601\ctg_opportunity_report.json
P:\docker\ctg_scanner\reports\2026\07\2026-07-16_203601\ctg_opportunity_report.csv
```

Validated:

```text
HTML exists and contains CTG content and score data
JSON status=success, opportunities=103
CSV rows=103
```

## Dashboard

Dashboard task is running and the listener is local-only:

```text
127.0.0.1:8088
```

Validated dashboard routes:

```text
/healthz
/
/opportunities
/reports
/scans
/watchlist
/configuration
```

All returned HTTP 200.

## Security

Validated:

```text
secret values outside .env: 0
unmasked api_key query params in logs/reports/output: 0
production .env broad inherited Users/Authenticated Users ACLs: removed
```

No prepared request URLs containing the SAM key were printed or persisted.

## Final Acceptance

```text
Production scanner root: P:\docker\ctg_scanner
Staging tree Q:\ctg_scanner: removed
Weekly scheduled task: installed and validated
Dashboard task: installed, running, local-only
Production database: initialized and populated
Reports: validated
Email: validated, two production scan digests sent
Release backup: P:\docker\backups\ctg_scanner\20260716_195812
Operational backup: created and validated under P:\docker\backups\ctg_scanner
```
