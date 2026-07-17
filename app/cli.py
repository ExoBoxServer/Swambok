from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import uvicorn

from . import APP_NAME, APP_VERSION
from .config import load_settings, validate_required
from .database import Database
from .logging_config import configure_logging
from .services.backup_service import BackupService
from .services.alignment_audit_service import AlignmentAuditService
from .services.history_service import HistoryService
from .services.mail_service import MailService
from .services.retrieval_diagnostic_service import RetrievalDiagnosticService
from .services.scanner_service import ScannerService
from .sources.sam_gov import DIAG_OK, SamGovClient
from .web.app import create_app


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ctg-oi", description=APP_NAME)
    parser.add_argument("--verbose", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init-db")
    sub.add_parser("health")
    sub.add_parser("validate-api")
    sub.add_parser("diagnose-sam")
    scan = sub.add_parser("scan")
    scan.add_argument("--days-back", type=int)
    scan.add_argument("--max-results", type=int)
    scan.add_argument("--no-email", action="store_true")

    audit = sub.add_parser("alignment-audit")
    audit.add_argument("--latest", action="store_true")
    audit.add_argument("--scan-id", type=int)
    audit.add_argument("--report-dir")
    audit.add_argument("--persist-evaluation", action="store_true")
    audit.add_argument("--send-email", action="store_true")

    retrieval = sub.add_parser("retrieval-diagnostic")
    retrieval.add_argument("--naics", help="Comma-separated NAICS list. Defaults to configured CTG profile.")
    retrieval.add_argument("--days-back", type=int, default=2)
    retrieval.add_argument("--limit", type=int, default=1)
    retrieval.add_argument("--report-dir")

    sub.add_parser("test-email")
    dashboard = sub.add_parser("dashboard")
    dashboard.add_argument("--host")
    dashboard.add_argument("--port", type=int)

    backup = sub.add_parser("backup")
    backup.add_argument("--destination")
    restore = sub.add_parser("restore")
    restore.add_argument("backup_root")
    restore.add_argument("--target")

    handoff = sub.add_parser("handoff")
    handoff.add_argument("opportunity_id", type=int)
    handoff.add_argument("--output-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = load_settings()
    configure_logging(settings, verbose=args.verbose)
    db = Database(settings.database_path)

    if args.command == "init-db":
        db.initialize()
        print(f"Initialized database: {settings.database_path}")
        return 0

    if args.command == "health":
        db.initialize()
        payload = {"settings": settings.safe_status(), "database": db.health()}
        print(json.dumps(payload, ensure_ascii=True, indent=2, default=str))
        return 0

    if args.command == "validate-api":
        for issue in validate_required(settings, require_api_key=True):
            print(issue)
            return 1
        ok, message = SamGovClient(settings).validate_api_key()
        print(message)
        return 0 if ok else 1

    if args.command == "diagnose-sam":
        exit_code, report = SamGovClient(settings).diagnose()
        print(json.dumps(report, ensure_ascii=True, indent=2, default=str))
        return exit_code

    if args.command == "scan":
        outcome = ScannerService(settings).run_scan(
            days_back=args.days_back,
            max_results=args.max_results,
            send_email=not args.no_email,
        )
        print(json.dumps(outcome.__dict__, indent=2, ensure_ascii=True, default=str))
        return outcome.exit_code

    if args.command == "alignment-audit":
        result = AlignmentAuditService(settings).run(
            scan_id=args.scan_id,
            latest=args.latest or args.scan_id is None,
            report_dir=Path(args.report_dir) if args.report_dir else None,
            persist_evaluation=args.persist_evaluation,
            send_email=args.send_email,
        )
        print(json.dumps(result, indent=2, ensure_ascii=True, default=str))
        return 0

    if args.command == "retrieval-diagnostic":
        naics_codes = [item.strip() for item in args.naics.split(",")] if args.naics else None
        result = RetrievalDiagnosticService(settings).run(
            naics_codes=naics_codes,
            days_back=args.days_back,
            limit=args.limit,
            report_dir=Path(args.report_dir) if args.report_dir else None,
        )
        print(json.dumps(result, indent=2, ensure_ascii=True, default=str))
        return 0 if result["summary"]["failed_queries"] == 0 else 2

    if args.command == "test-email":
        db.initialize()
        status = MailService(settings, db).send_test()
        print(f"Email test status: {status}")
        return 0 if status == "sent" else 1

    if args.command == "dashboard":
        host = args.host or settings.dashboard_host
        port = args.port or settings.dashboard_port
        app = create_app(settings)
        uvicorn.run(app, host=host, port=port)
        return 0

    if args.command == "backup":
        destination = Path(args.destination) if args.destination else None
        backup = BackupService(settings).create_backup(destination)
        valid = BackupService(settings).validate_backup(backup)
        print(f"Backup created: {backup}")
        print(f"Backup validation: {'passed' if valid else 'failed'}")
        return 0 if valid else 1

    if args.command == "restore":
        target = Path(args.target) if args.target else None
        restored = BackupService(settings).restore_backup(Path(args.backup_root), target)
        print(f"Restored backup into: {restored}")
        return 0

    if args.command == "handoff":
        db.initialize()
        output = HistoryService(db).export_handoff_package(args.opportunity_id, Path(args.output_dir))
        print(f"Handoff package created: {output}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
