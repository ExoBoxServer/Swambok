from __future__ import annotations

import json
import logging
import os
import shutil
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from ..config import Settings, validate_required
from ..database import Database
from ..intelligence.ai_review import AIReviewer
from ..intelligence.normalizer import normalize_opportunity
from ..intelligence.profiles import ProfileStore
from ..intelligence.scoring import OpportunityScorer
from ..models import NormalizedOpportunity, ScanOutcome, ScoreResult
from ..reporting.csv_export import write_csv_report
from ..reporting.email_digest import render_email_digest
from ..reporting.html_report import write_html_report
from ..reporting.json_export import write_json_report
from ..sources.sam_gov import SamGovClient
from .mail_service import MailService

log = logging.getLogger(__name__)


@contextmanager
def scan_lock(lock_path: Path) -> Iterator[None]:
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    try:
        fd = os.open(str(lock_path), flags)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(json.dumps({"pid": os.getpid(), "started_at": datetime.now(timezone.utc).isoformat()}))
        yield
    except FileExistsError as exc:
        raise RuntimeError(f"Another scan appears to be running. Lock file exists: {lock_path}") from exc
    finally:
        try:
            lock_path.unlink()
        except FileNotFoundError:
            pass


class ScannerService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.db = Database(settings.database_path)
        self.profiles = ProfileStore(settings.root / "config")
        self.client = SamGovClient(settings)
        self.scorer = OpportunityScorer(self.profiles, self.settings)
        self.ai = AIReviewer(settings)
        self.mail = MailService(settings, self.db)

    def run_scan(self, days_back: Optional[int] = None, max_results: Optional[int] = None, send_email: bool = True) -> ScanOutcome:
        self.db.initialize()
        errors = list(validate_required(self.settings, require_api_key=True))
        if errors:
            raise RuntimeError("; ".join(errors))

        if max_results is not None:
            object.__setattr__(self.settings, "max_results_per_query", max_results)
        days = days_back if days_back is not None else self.settings.scan_lookback_days
        scan_run_id = self.db.start_scan_run(days)
        started = time.monotonic()
        rows: List[Dict[str, Any]] = []
        failed_queries: List[Dict[str, Any]] = []
        total_records = 0
        request_count = 0
        new_count = 0
        changed_count = 0
        watched_changes = 0
        seen_notice_ids: set[str] = set()
        raw_notice_ids_seen: set[str] = set()
        retrieval_queries: List[Dict[str, Any]] = []

        with scan_lock(self.settings.lock_path):
            for naics in self.profiles.naics_codes():
                result = self.client.fetch_naics(naics, days)
                request_count += result.request_count
                total_records += len(result.records)
                raw_ids = [self._raw_notice_id(record) for record in result.records]
                raw_ids = [notice_id for notice_id in raw_ids if notice_id]
                raw_unique = set(raw_ids)
                cross_query_duplicates = sorted(raw_unique & raw_notice_ids_seen)
                returned_naics_codes = sorted(
                    {
                        str(record.get("naicsCode") or record.get("naics") or "").strip()
                        for record in result.records
                        if str(record.get("naicsCode") or record.get("naics") or "").strip()
                    }
                )
                retrieval_queries.append(
                    {
                        "requested_naics": naics,
                        "status": result.status,
                        "records_returned": len(result.records),
                        "unique_raw_notice_ids": len(raw_unique),
                        "cross_query_duplicate_count": len(cross_query_duplicates),
                        "returned_naics_codes": returned_naics_codes,
                        "returned_naics_mismatch_count": sum(
                            1
                            for record in result.records
                            if str(record.get("naicsCode") or record.get("naics") or "").strip()
                            and str(record.get("naicsCode") or record.get("naics") or "").strip() != str(naics)
                        ),
                    }
                )
                self.db.add_query_run(scan_run_id, naics, result.status, len(result.records), result.request_count, result.error_message)
                if result.status != "success":
                    failed_queries.append(result.__dict__.copy())
                    self.db.record_error(scan_run_id, "sam_gov", "warning", result.error_message or "NAICS query failed", {"naics": naics})
                for record in result.records:
                    try:
                        opp = normalize_opportunity(record, self.profiles)
                    except Exception as exc:
                        self.db.record_error(scan_run_id, "normalizer", "warning", f"Malformed SAM record skipped: {exc}", {"naics": naics})
                        continue
                    if opp.notice_id in seen_notice_ids:
                        continue
                    seen_notice_ids.add(opp.notice_id)
                    opportunity_id, is_new, changes = self.db.upsert_opportunity(opp, scan_run_id)
                    score = self.scorer.score(opp)
                    ai_review = self.ai.review(opp, score)
                    score.ai_summary = ai_review.get("executive_summary", "")
                    self.db.add_score(opportunity_id, scan_run_id, score)
                    if is_new:
                        new_count += 1
                    elif changes:
                        changed_count += 1
                    detail = self.db.get_opportunity_detail(opportunity_id)
                    if changes and detail and detail["watch_state"]:
                        watched_changes += 1
                    rows.append(self._report_row(opportunity_id, opp, score, changes, is_new=is_new))
                raw_notice_ids_seen.update(raw_unique)

        rows.sort(key=lambda row: int(row.get("overall_score") or 0), reverse=True)
        high_priority = sum(1 for row in rows if row.get("recommendation") == "PURSUE")
        review_count = sum(1 for row in rows if row.get("recommendation") == "REVIEW")
        teaming_count = sum(1 for row in rows if row.get("recommendation") in {"TEAM", "PARTNER"})
        skipped_count = sum(1 for row in rows if row.get("recommendation") in {"SKIP", "DISQUALIFIED", "IGNORE", "NON-CORE"})
        duration = round(time.monotonic() - started, 2)

        if failed_queries and len(failed_queries) == len(self.profiles.naics_codes()) and not rows:
            status = "failed"
            exit_code = 1
        elif failed_queries:
            status = "degraded"
            exit_code = 2
        else:
            status = "success"
            exit_code = 0

        context = self._report_context(
            scan_run_id,
            status,
            rows,
            failed_queries,
            errors,
            total_records,
            new_count,
            changed_count,
            watched_changes,
            high_priority,
            review_count,
            teaming_count,
            skipped_count,
            duration,
            request_count,
            self._retrieval_summary(retrieval_queries),
        )
        report_dir, html_path = self._write_reports(scan_run_id, context)
        email_status = "not_sent"
        if send_email:
            subject, text_body, html_body = render_email_digest(context)
            email_status = self.mail.send_digest(scan_run_id, subject, text_body, html_body, [html_path])
            if email_status == "failed":
                status = "email_failed"
                exit_code = 3

        self.db.finish_scan_run(
            scan_run_id,
            status=status,
            exit_code=exit_code,
            total_queries=len(self.profiles.naics_codes()),
            failed_queries=len(failed_queries),
            total_records=total_records,
            unique_opportunities=len(rows),
            new_count=new_count,
            changed_count=changed_count,
            watched_changes=watched_changes,
            high_priority_count=high_priority,
            review_count=review_count,
            teaming_count=teaming_count,
            skipped_count=skipped_count,
            report_dir=str(report_dir),
            error_summary="; ".join(errors + [q.get("error_message", "") for q in failed_queries if q.get("error_message")])[:4000],
            duration_seconds=duration,
            request_count=request_count,
        )
        return ScanOutcome(
            scan_run_id=scan_run_id,
            status=status,
            exit_code=exit_code,
            report_dir=str(report_dir),
            total_records=total_records,
            unique_opportunities=len(rows),
            new_count=new_count,
            changed_count=changed_count,
            failed_queries=len(failed_queries),
            high_priority_count=high_priority,
            review_count=review_count,
            teaming_count=teaming_count,
            skipped_count=skipped_count,
            email_status=email_status,
            errors=errors,
        )

    def _report_row(
        self,
        opportunity_id: int,
        opp: NormalizedOpportunity,
        score: ScoreResult,
        changes: List[Dict[str, str]],
        is_new: bool = False,
    ) -> Dict[str, Any]:
        return {
            "opportunity_id": opportunity_id,
            "notice_id": opp.notice_id,
            "solicitation_number": opp.solicitation_number,
            "title": opp.title,
            "description": opp.description,
            "agency": opp.agency,
            "notice_type": opp.notice_type,
            "posted_date": opp.posted_date,
            "response_deadline": opp.response_deadline,
            "deadline_urgent": self._deadline_urgent(opp.response_deadline),
            "naics": opp.naics,
            "psc": opp.psc,
            "set_aside": opp.set_aside_description or opp.set_aside_code,
            "capability_lane": opp.capability_lane,
            "overall_score": score.overall_score,
            "recommendation": score.recommendation,
            "pursuit_model": score.pursuit_model,
            "component_scores": score.component_scores,
            "reasons": score.reasons,
            "risks": score.risks,
            "blockers": score.blockers,
            "likely_value_band": score.likely_value_band,
            "bid_effort": score.bid_effort,
            "delivery_complexity": score.delivery_complexity,
            "working_capital_pressure": score.working_capital_pressure,
            "alignment_model_version": score.alignment_model_version,
            "evaluation_timestamp": score.evaluation_timestamp,
            "rule_hash": score.rule_hash,
            "matched_capabilities": score.matched_capabilities,
            "eligibility_status": score.eligibility_status,
            "next_action": score.next_action,
            "sam_link": opp.sam_link,
            "changes": changes,
            "is_new": is_new,
            "is_changed": bool(changes) and not is_new,
        }

    def _deadline_urgent(self, deadline: str) -> bool:
        if not deadline:
            return False
        try:
            dt = datetime.fromisoformat(deadline.replace("Z", "+00:00")[:25])
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            days = (dt - datetime.now(timezone.utc)).days
            return 0 <= days <= 7
        except ValueError:
            return False

    def _report_context(
        self,
        scan_run_id: int,
        status: str,
        rows: List[Dict[str, Any]],
        failed_queries: List[Dict[str, Any]],
        errors: List[str],
        total_records: int,
        new_count: int,
        changed_count: int,
        watched_changes: int,
        high_priority: int,
        review_count: int,
        teaming_count: int,
        skipped_count: int,
        duration: float,
        request_count: int,
        retrieval_diagnostics: Dict[str, Any],
    ) -> Dict[str, Any]:
        return {
            "summary": {
                "scan_run_id": scan_run_id,
                "status": status,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "total_records": total_records,
                "total_opportunities": len(rows),
                "new_count": new_count,
                "changed_count": changed_count,
                "watched_changes": watched_changes,
                "high_priority_count": high_priority,
                "review_count": review_count,
                "teaming_count": teaming_count,
                "skipped_count": skipped_count,
                "duration_seconds": duration,
                "request_count": request_count,
                "query_coverage": len(self.profiles.naics_codes()) - len(failed_queries),
                "failed_queries": len(failed_queries),
            },
            "failed_queries": failed_queries,
            "errors": errors,
            "retrieval_diagnostics": retrieval_diagnostics,
            "opportunities": rows,
        }

    def _write_reports(self, scan_run_id: int, context: Dict[str, Any]) -> tuple[Path, Path]:
        now = datetime.now()
        base_dir = self.settings.reports_dir / now.strftime("%Y") / now.strftime("%m") / now.strftime("%Y-%m-%d_%H%M%S")
        report_dir = base_dir
        suffix = 1
        while report_dir.exists():
            suffix += 1
            report_dir = base_dir.with_name(f"{base_dir.name}_{suffix}")
        report_dir.mkdir(parents=True, exist_ok=False)
        html_path = write_html_report(report_dir / "ctg_opportunity_report.html", context)
        json_path = write_json_report(report_dir / "ctg_opportunity_report.json", context)
        csv_path = write_csv_report(report_dir / "ctg_opportunity_report.csv", context["opportunities"])
        self.db.add_report(scan_run_id, "html", html_path)
        self.db.add_report(scan_run_id, "json", json_path)
        self.db.add_report(scan_run_id, "csv", csv_path)
        if self.settings.extra_report_output_path:
            try:
                self.settings.extra_report_output_path.mkdir(parents=True, exist_ok=True)
                shutil.copy2(html_path, self.settings.extra_report_output_path / html_path.name)
            except Exception as exc:
                self.db.record_error(scan_run_id, "reporting", "warning", f"Could not copy report to extra output path: {exc}")
        return report_dir, html_path

    def _raw_notice_id(self, record: Dict[str, Any]) -> str:
        return str(record.get("noticeId") or record.get("notice_id") or record.get("id") or "").strip()

    def _retrieval_summary(self, queries: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "query_count": len(queries),
            "records_returned": sum(int(query.get("records_returned") or 0) for query in queries),
            "unique_raw_notice_ids": sum(int(query.get("unique_raw_notice_ids") or 0) for query in queries),
            "cross_query_duplicate_count": sum(int(query.get("cross_query_duplicate_count") or 0) for query in queries),
            "returned_naics_mismatch_count": sum(int(query.get("returned_naics_mismatch_count") or 0) for query in queries),
            "queries": queries,
        }
