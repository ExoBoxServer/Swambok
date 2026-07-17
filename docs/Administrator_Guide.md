# Administrator Guide

Administrators manage `.env`, the Python environment, Task Scheduler, backups, and dashboard binding.

Daily checks:

- Review `P:\docker\ctg_scanner\logs\ctg_opportunity_intelligence.log`.
- Open the dashboard health page at `http://127.0.0.1:8088/health`.
- Confirm recent report output under `P:\docker\ctg_scanner\reports`.
- Confirm scheduled task history for `Computer_TG Opportunity Intelligence Weekly Scan`.

Secrets are masked in the dashboard configuration page and must not be copied into tickets, reports, or documentation.
