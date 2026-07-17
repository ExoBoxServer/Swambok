from __future__ import annotations

import argparse
import json

import uvicorn

from . import APP_VERSION
from .config import load_settings
from .db import Database
from .ingestion import IngestionService
from .seed import DEMO_ACCOUNTS, seed_demo


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(prog="swambok", description="Swambok local operator CLI")
    command.add_argument("--version", action="version", version=APP_VERSION)
    sub = command.add_subparsers(dest="command", required=True)
    sub.add_parser("migrate", help="Apply pending database migrations")
    seed = sub.add_parser("seed-demo", help="Load deterministic demo accounts and fixtures")
    seed.add_argument("--reset", action="store_true", help="Reset only the local Swambok demo database before seeding")
    run = sub.add_parser("serve", help="Run the local Swambok web application")
    run.add_argument("--host", default=None)
    run.add_argument("--port", type=int, default=None)
    ingest = sub.add_parser("ingest", help="Ingest fixtures or configured live opportunity sources")
    ingest.add_argument("--source", choices=["auto", "fixtures", "sam", "grants", "all"], default="auto")
    ingest.add_argument("--keyword", default="")
    ingest.add_argument("--naics", default="")
    ingest.add_argument("--days-back", type=int, default=30)
    ingest.add_argument("--page-size", type=int, default=100)
    ingest.add_argument("--max-pages", type=int, default=5)
    sub.add_parser("demo-credentials", help="Print deterministic judge login identifiers")
    sub.add_parser("health", help="Check local database and schema state")
    return command


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    settings = load_settings()
    db = Database(settings.database_path, settings.migrations_dir)
    if args.command == "migrate":
        print(json.dumps({"applied": db.migrate(), "database": str(settings.database_path)}, indent=2))
        return 0
    if args.command == "seed-demo":
        print(json.dumps(seed_demo(db, settings, reset=args.reset), indent=2))
        return 0
    if args.command == "serve":
        db.migrate()
        uvicorn.run("swambok.web:create_app", factory=True, host=args.host or settings.host, port=args.port or settings.port, reload=False)
        return 0
    if args.command == "ingest":
        db.migrate()
        results = IngestionService(db, settings).ingest(
            args.source,
            keyword=args.keyword,
            naics=args.naics,
            days_back=args.days_back,
            page_size=args.page_size,
            max_pages=args.max_pages,
        )
        print(json.dumps([{"source": result.source, "mode": result.mode, "records": len(result.opportunities), "pages": result.pages, "partial": result.partial, "errors": result.errors} for result in results], indent=2))
        return 2 if any(result.partial or result.errors for result in results) else 0
    if args.command == "demo-credentials":
        print(json.dumps({email: {"display_name": values[1], "password": values[2], "role": values[3]} for email, values in DEMO_ACCOUNTS.items()}, indent=2))
        return 0
    if args.command == "health":
        db.migrate()
        row = db.one("SELECT MAX(version) version FROM schema_migrations")
        print(json.dumps({"status": "ok", "database": str(settings.database_path), "schema": row["version"] if row else 0, "mode": "demo" if settings.demo_mode else "live"}, indent=2))
        return 0
    return 1
