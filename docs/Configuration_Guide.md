# Configuration Guide

Configuration lives in `.env`.

Important settings:

- `SAM_API_KEY`: SAM.gov public API key.
- `SAM_API_BASE_URL`: default `https://api.sam.gov/prod/opportunities/v2/search`.
- `SCAN_LOOKBACK_DAYS`: default `10`.
- `MAX_RESULTS_PER_QUERY`: per-NAICS cap.
- `SAM_PAGE_SIZE`: per-request SAM page size for bounded pagination.
- `DATABASE_PATH`, `REPORTS_DIR`, `LOGS_DIR`, `BACKUPS_DIR`, `LOCK_PATH`: production storage.
- `EMAIL_ENABLED`, `SMTP_*`, `EMAIL_TO`: Gmail SMTP digest delivery.
- `DASHBOARD_HOST`: default `127.0.0.1`.
- `DASHBOARD_AUTH_ENABLED`: optional internal HTTP Basic auth.
- `AI_REVIEW_ENABLED`: optional AI review. The deterministic scanner works without AI.

Do not store credentials in scripts, reports, docs, or source files.
