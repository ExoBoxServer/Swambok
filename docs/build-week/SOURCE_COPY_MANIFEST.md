# Source Copy Manifest

## Copy Record

- Source: `P:\docker\ctg_scanner`
- Destination: `Q:\Swambok`
- Local start: 2026-07-17 16:47:42 America/Chicago
- Method: `robocopy` with recursive copy, data/attribute/timestamp preservation, junction exclusion, two retries, and one-second retry wait.
- Result: 120 reusable files copied; `robocopy` exit code 1 (files copied successfully, no failures).
- Source Git repository: none detected.

## Included

Application source, tests, dependency manifests, `.env.example`, JSON capability/scoring/NAICS taxonomies, documentation, Docker Compose, PowerShell/operator scripts, and empty reusable source directories were copied.

## Excluded

`.git`, `.env`, credential-bearing environment variants, `venv`, `.venv`, `__pycache__`, `.pytest_cache`, logs, reports, generated output, production databases, PID/runtime state, lock files, `node_modules`, build/dist/coverage output, and common certificate/key artifacts were excluded. The inspected production `data` directory contained only two databases plus dashboard PID/runtime JSON, so the entire directory was excluded. `config/runtime.json` was removed immediately after copy because inspection confirmed it was production machine state.

## Security Review

No production `.env`, database, PID state, private key, customer upload, or credential file was copied. A content-pattern scan found only placeholder assignments and variable names in safe examples, source, documentation, and tests. No live secret value was identified. The safe example configuration will be rewritten for Swambok before delivery.

## Intentional Transformations

- Omitted production and generated artifacts listed above.
- Removed copied `config/runtime.json` after classifying it as production-only runtime configuration.
- Added Build Week provenance records and a stricter `.gitignore` before the baseline commit.

The machine-readable companion `INITIAL_SOURCE_MANIFEST.json` records relative paths, sizes, and SHA-256 hashes for the copied baseline source before Swambok feature changes.
