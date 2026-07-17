# Architecture

Computer_TG Opportunity Intelligence is a native Python internal service.

Core modules:

- `app.sources.sam_gov`: SAM.gov Opportunities v2 API client with pagination, retry, backoff, Retry-After handling, timeouts, and safe logging.
- `app.intelligence.normalizer`: converts SAM records into a stable internal opportunity schema and content hashes.
- `app.intelligence.scoring`: deterministic multi-component CTG fit scoring.
- `app.services.scanner_service`: scan orchestration, locking, persistence, reports, and email flow.
- `app.database`: SQLite schema and persistence.
- `app.reporting`: HTML, JSON, CSV, and email digest rendering.
- `app.web`: FastAPI server-rendered internal dashboard.

The scanner and dashboard are independent. Scheduled scans run from the CLI and do not require the dashboard to be running.
