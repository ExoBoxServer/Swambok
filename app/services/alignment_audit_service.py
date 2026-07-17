from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..config import Settings
from ..database import Database
from ..intelligence.scoring import ACTIONABLE_RECOMMENDATIONS, OpportunityScorer
from ..intelligence.profiles import ProfileStore
from ..models import NormalizedOpportunity
from .mail_service import MailService


RECOMMENDATION_RANK = {
    "DISQUALIFIED": 0,
    "NON-CORE": 1,
    "IGNORE": 1,
    "SKIP": 1,
    "WATCH": 2,
    "PARTNER": 3,
    "TEAM": 3,
    "REVIEW": 4,
    "PURSUE": 5,
}


def _json_load(value: str, default: Any) -> Any:
    try:
        return json.loads(value or "")
    except Exception:
        return default


def _row_to_opportunity(row) -> NormalizedOpportunity:
    return NormalizedOpportunity(
        notice_id=row["notice_id"] or "",
        fallback_key=row["fallback_key"] or "",
        solicitation_number=row["solicitation_number"] or "",
        title=row["title"] or "",
        description=row["description"] or "",
        agency=row["agency"] or "",
        sub_agency=row["sub_agency"] or "",
        office=row["office"] or "",
        notice_type=row["notice_type"] or "",
        posted_date=row["posted_date"] or "",
        response_deadline=row["response_deadline"] or "",
        archive_date=row["archive_date"] or "",
        naics=row["naics"] or "",
        psc=row["psc"] or "",
        set_aside_code=row["set_aside_code"] or "",
        set_aside_description=row["set_aside_description"] or "",
        place_of_performance=_json_load(row["place_of_performance_json"], {}),
        contacts=_json_load(row["contacts_json"], []),
        sam_link=row["sam_link"] or "",
        resource_links=_json_load(row["resource_links_json"], []),
        attachment_metadata=_json_load(row["attachment_metadata_json"], []),
        active_state=row["active_state"] or "",
        source_payload_hash=row["source_payload_hash"] or "",
        normalized_content_hash=row["normalized_content_hash"] or "",
        source_snapshot=_json_load(row["source_snapshot_json"], {}),
        capability_lane=row["capability_lane"] or "",
    )


class AlignmentAuditService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.db = Database(settings.database_path)
        self.profiles = ProfileStore(settings.root / "config")
        self.scorer = OpportunityScorer(self.profiles, settings)
        self.mail = MailService(settings, self.db)

    def run(
        self,
        *,
        scan_id: Optional[int] = None,
        latest: bool = False,
        report_dir: Optional[Path] = None,
        persist_evaluation: bool = False,
        send_email: bool = False,
    ) -> Dict[str, Any]:
        self.db.initialize()
        target_scan = self._target_scan(scan_id=scan_id, latest=latest)
        rows = self._score_rows(int(target_scan["id"]))
        generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        output_rows: List[Dict[str, Any]] = []
        transition: Dict[str, Counter] = defaultdict(Counter)
        promoted: List[Dict[str, Any]] = []
        demoted: List[Dict[str, Any]] = []
        old_false_positive = 0
        reduced_false_positive = 0

        for row in rows:
            opp = _row_to_opportunity(row)
            score = self.scorer.score(opp)
            old_rec = row["previous_recommendation"] or "UNSCORED"
            new_rec = score.recommendation
            transition[old_rec][new_rec] += 1

            previous_reasons = " ".join(_json_load(row["previous_reasons_json"], []) + _json_load(row["previous_risks_json"], []))
            was_old_actionable = old_rec in ACTIONABLE_RECOMMENDATIONS
            is_new_actionable = new_rec in ACTIONABLE_RECOMMENDATIONS
            if was_old_actionable and "No strong CTG capability" in previous_reasons:
                old_false_positive += 1
                if not is_new_actionable:
                    reduced_false_positive += 1

            audit_row = {
                "opportunity_id": row["opportunity_id"],
                "notice_id": opp.notice_id,
                "title": opp.title,
                "agency": opp.agency,
                "naics": opp.naics,
                "old_score": row["previous_score"],
                "old_recommendation": old_rec,
                "new_score": score.overall_score,
                "new_recommendation": new_rec,
                "score_delta": score.overall_score - int(row["previous_score"] or 0),
                "pursuit_model": score.pursuit_model,
                "eligibility_status": score.eligibility_status,
                "matched_capabilities": score.matched_capabilities,
                "blockers": score.blockers,
                "risks": score.risks,
                "next_action": score.next_action,
                "sam_link": opp.sam_link,
                "alignment_model_version": score.alignment_model_version,
                "rule_hash": score.rule_hash,
            }
            output_rows.append(audit_row)

            rank_delta = RECOMMENDATION_RANK.get(new_rec, 0) - RECOMMENDATION_RANK.get(old_rec, 0)
            if rank_delta > 0:
                promoted.append(audit_row)
            elif rank_delta < 0:
                demoted.append(audit_row)

            if persist_evaluation:
                self.db.add_score(int(row["opportunity_id"]), int(target_scan["id"]), score)

        output_rows.sort(key=lambda item: (RECOMMENDATION_RANK.get(item["new_recommendation"], 0), item["new_score"]), reverse=True)
        promoted.sort(key=lambda item: item["score_delta"], reverse=True)
        demoted.sort(key=lambda item: item["score_delta"])

        summary = {
            "scan_run_id": int(target_scan["id"]),
            "scan_completed_at": target_scan["completed_at"],
            "generated_at": generated_at,
            "alignment_model_version": self.scorer.model_version,
            "rule_hash": self.scorer.score(_row_to_opportunity(rows[0])).rule_hash if rows else "",
            "total_scored": len(output_rows),
            "transition_matrix": {old: dict(counter) for old, counter in sorted(transition.items())},
            "promoted_count": len(promoted),
            "demoted_count": len(demoted),
            "old_false_positive_candidates": old_false_positive,
            "false_positive_reduction": reduced_false_positive,
            "persisted_evaluation": persist_evaluation,
            "email_requested": send_email,
        }

        artifact_dir = self._report_dir(report_dir)
        artifacts = self._write_artifacts(artifact_dir, summary, output_rows, promoted, demoted)
        email_status = "not_sent"
        if send_email:
            email_status = self._send_email(summary, artifacts["html"])
        summary["email_status"] = email_status
        summary["artifacts"] = artifacts
        return summary

    def _target_scan(self, *, scan_id: Optional[int], latest: bool):
        if scan_id is not None:
            with self.db.connect() as conn:
                row = conn.execute("SELECT * FROM scan_runs WHERE id = ?", (scan_id,)).fetchone()
        else:
            row = self.db.latest_successful_scan() if latest else self.db.latest_successful_scan()
        if row is None:
            raise RuntimeError("No matching successful scan run was found for alignment audit.")
        return row

    def _score_rows(self, scan_id: int):
        with self.db.connect() as conn:
            return conn.execute(
                """
                SELECT o.id AS opportunity_id, o.*, s.overall_score AS previous_score,
                       s.recommendation AS previous_recommendation,
                       s.reasons_json AS previous_reasons_json,
                       s.risks_json AS previous_risks_json
                FROM opportunity_scores s
                JOIN opportunities o ON o.id = s.opportunity_id
                WHERE s.scan_run_id = ?
                ORDER BY s.overall_score DESC, o.response_deadline ASC
                """,
                (scan_id,),
            ).fetchall()

    def _report_dir(self, report_dir: Optional[Path]) -> Path:
        if report_dir is not None:
            output = report_dir
        else:
            stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
            output = self.settings.reports_dir / "alignment_audits" / stamp
        output.mkdir(parents=True, exist_ok=True)
        return output

    def _write_artifacts(
        self,
        report_dir: Path,
        summary: Dict[str, Any],
        rows: List[Dict[str, Any]],
        promoted: List[Dict[str, Any]],
        demoted: List[Dict[str, Any]],
    ) -> Dict[str, str]:
        json_path = report_dir / "alignment_audit.json"
        csv_path = report_dir / "alignment_audit.csv"
        html_path = report_dir / "alignment_audit.html"
        payload = {
            "summary": summary,
            "opportunities": rows,
            "promoted": promoted[:50],
            "demoted": demoted[:50],
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=True, indent=2, default=str), encoding="utf-8")
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            fieldnames = [
                "opportunity_id",
                "notice_id",
                "title",
                "agency",
                "naics",
                "old_score",
                "old_recommendation",
                "new_score",
                "new_recommendation",
                "score_delta",
                "eligibility_status",
                "matched_capabilities",
                "next_action",
                "sam_link",
                "alignment_model_version",
                "rule_hash",
            ]
            writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        html_path.write_text(self._render_html(payload), encoding="utf-8")
        return {"json": str(json_path), "csv": str(csv_path), "html": str(html_path)}

    def _render_html(self, payload: Dict[str, Any]) -> str:
        summary = payload["summary"]
        rows = payload["opportunities"]
        matrix_rows = []
        for old, targets in summary["transition_matrix"].items():
            for new, count in targets.items():
                matrix_rows.append(f"<tr><td>{escape(old)}</td><td>{escape(new)}</td><td>{count}</td></tr>")
        opportunity_rows = []
        for row in rows[:150]:
            caps = ", ".join(row.get("matched_capabilities", [])[:5])
            opportunity_rows.append(
                "<tr>"
                f"<td>{escape(str(row['old_recommendation']))} {escape(str(row['old_score']))}</td>"
                f"<td>{escape(str(row['new_recommendation']))} {escape(str(row['new_score']))}</td>"
                f"<td>{escape(str(row['score_delta']))}</td>"
                f"<td><a href=\"{escape(str(row.get('sam_link') or '#'))}\">{escape(str(row['title']))}</a></td>"
                f"<td>{escape(str(row['naics']))}</td>"
                f"<td>{escape(caps)}</td>"
                f"<td>{escape(str(row.get('eligibility_status') or ''))}</td>"
                "</tr>"
            )
        return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>CTG Alignment Audit v1.1</title>
  <style>
    body {{ margin: 0; background: #f3f5f8; color: #172033; font: 14px/1.45 "Segoe UI", Arial, sans-serif; }}
    header {{ background: #172033; color: white; padding: 26px 32px; }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 22px; }}
    table {{ width: 100%; border-collapse: collapse; background: white; margin: 12px 0 24px; }}
    th, td {{ border-bottom: 1px solid #d8dee8; padding: 8px 10px; text-align: left; vertical-align: top; }}
    th {{ background: #e9eef7; font-size: 12px; text-transform: uppercase; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-top: 16px; }}
    .metric {{ background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.2); border-radius: 8px; padding: 12px; }}
    .metric strong {{ display: block; font-size: 24px; }}
  </style>
</head>
<body>
  <header>
    <h1>CTG Alignment Audit v1.1</h1>
    <p>Scan {escape(str(summary['scan_run_id']))} · generated {escape(str(summary['generated_at']))}</p>
    <div class="grid">
      <div class="metric"><strong>{summary['total_scored']}</strong>Scored</div>
      <div class="metric"><strong>{summary['promoted_count']}</strong>Promoted</div>
      <div class="metric"><strong>{summary['demoted_count']}</strong>Demoted</div>
      <div class="metric"><strong>{summary['false_positive_reduction']}</strong>False-positive reductions</div>
    </div>
  </header>
  <main>
    <h2>Transition Matrix</h2>
    <table><tr><th>Old</th><th>New</th><th>Count</th></tr>{''.join(matrix_rows)}</table>
    <h2>Rescored Opportunities</h2>
    <table><tr><th>Old</th><th>New</th><th>Delta</th><th>Opportunity</th><th>NAICS</th><th>Matched Capabilities</th><th>Eligibility</th></tr>{''.join(opportunity_rows)}</table>
  </main>
</body>
</html>"""

    def _send_email(self, summary: Dict[str, Any], html_path: str) -> str:
        subject = f"CTG alignment audit v1.1: {summary['demoted_count']} demoted, {summary['promoted_count']} promoted"
        body = (
            "CTG Alignment Audit v1.1\n"
            f"Scan: {summary['scan_run_id']}\n"
            f"Scored: {summary['total_scored']}\n"
            f"Demoted: {summary['demoted_count']}\n"
            f"Promoted: {summary['promoted_count']}\n"
            f"False-positive reductions: {summary['false_positive_reduction']}\n"
        )
        html = "<html><body><pre>" + escape(body) + "</pre></body></html>"
        return self.mail.send_digest(None, subject, body, html, [Path(html_path)])
