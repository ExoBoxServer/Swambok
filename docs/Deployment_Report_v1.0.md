# Computer_TG Opportunity Intelligence Deployment Report

Version: 1.0
Date: 2026-07-16 local / 2026-07-17 UTC

## Promotion

Validated staging source:

```text
Q:\ctg_scanner
```

Production target:

```text
P:\docker\ctg_scanner
```

Release backup package:

```text
P:\docker\backups\ctg_scanner\20260716_195812
```

The production tree was deployed from the validated CTG scanner source, with `venv`, staging runtime data, staging reports, staging logs, and staging backups excluded from the production source copy.

## Production Configuration

Production `.env` was normalized to use:

```text
DATABASE_PATH=P:\docker\ctg_scanner\data\ctg_opportunity_intelligence.db
REPORTS_DIR=P:\docker\ctg_scanner\reports
LOGS_DIR=P:\docker\ctg_scanner\logs
BACKUPS_DIR=P:\docker\backups\ctg_scanner
LOCK_PATH=P:\docker\ctg_scanner\data\scan.lock
EXTRA_REPORT_OUTPUT_PATH=P:\docker\ctg_scanner\output
DASHBOARD_HOST=127.0.0.1
DASHBOARD_PORT=8088
```

Secrets remain only in `.env`. The production `.env` ACL was restricted to `EXO-BOX\eclip`, `BUILTIN\Administrators`, and `NT AUTHORITY\SYSTEM`.

## Environment

- Python: 3.12.10
- Virtual environment: `P:\docker\ctg_scanner\venv`
- Dependency install: completed from `requirements.txt`
- Database schema: initialized, schema version `1`

## Tasks Installed

Weekly scanner:

```text
Computer_TG Opportunity Intelligence Weekly Scan
```

- Schedule: Mondays at 07:00 local
- Next run after deployment: 2026-07-20 07:00 local
- Multiple instances: `IgnoreNew`
- Last run result during deployment validation: `0`

Dashboard:

```text
Computer_TG Opportunity Intelligence Dashboard
```

- Trigger: current user logon
- Runtime: continuous dashboard process
- Bind address: `127.0.0.1:8088`
- Multiple instances: `IgnoreNew`

## Scope Boundaries

No Cloudflare Tunnel or public exposure was configured.

No speculative features were added during promotion.

## Final Cleanup

After production validation passed, the staging tree was removed:

```text
Q:\ctg_scanner
```

Post-cleanup health confirmed production operates entirely from:

```text
P:\docker\ctg_scanner
```
