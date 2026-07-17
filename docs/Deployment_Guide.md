# Deployment Guide

Production target: `P:\docker\ctg_scanner`.

Deployment steps:

1. Back up any existing production target to `P:\docker\backups\ctg_scanner\<timestamp>`.
2. Copy the validated source into `P:\docker\ctg_scanner`.
3. Create a Python 3.12 virtual environment.
4. Install `requirements.txt`.
5. Confirm `.env` has production paths and secrets.
6. Run `python -m app init-db`.
7. Run `python -m app validate-api`.
8. Run `python -m app scan --no-email`.
9. Start the dashboard with `python -m app dashboard`.
10. Install the scheduled task only after validation.

Docker Compose is supplied for dashboard hosting, but native Python is the primary production path because Windows Task Scheduler and local report storage are operational requirements.
