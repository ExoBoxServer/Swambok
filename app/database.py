from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence

from .models import NormalizedOpportunity, ScoreResult


SCHEMA_VERSION = 2


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, default=str)


class Database:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS schema_version (
                    version INTEGER NOT NULL,
                    applied_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS scan_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    status TEXT NOT NULL,
                    exit_code INTEGER DEFAULT 1,
                    days_back INTEGER,
                    total_queries INTEGER DEFAULT 0,
                    failed_queries INTEGER DEFAULT 0,
                    total_records INTEGER DEFAULT 0,
                    unique_opportunities INTEGER DEFAULT 0,
                    new_count INTEGER DEFAULT 0,
                    changed_count INTEGER DEFAULT 0,
                    watched_changes INTEGER DEFAULT 0,
                    high_priority_count INTEGER DEFAULT 0,
                    review_count INTEGER DEFAULT 0,
                    teaming_count INTEGER DEFAULT 0,
                    skipped_count INTEGER DEFAULT 0,
                    report_dir TEXT,
                    error_summary TEXT,
                    duration_seconds REAL DEFAULT 0,
                    request_count INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS query_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_run_id INTEGER NOT NULL REFERENCES scan_runs(id) ON DELETE CASCADE,
                    naics TEXT NOT NULL,
                    status TEXT NOT NULL,
                    result_count INTEGER DEFAULT 0,
                    request_count INTEGER DEFAULT 0,
                    error_message TEXT,
                    started_at TEXT NOT NULL,
                    completed_at TEXT
                );

                CREATE TABLE IF NOT EXISTS opportunities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    notice_id TEXT NOT NULL UNIQUE,
                    fallback_key TEXT NOT NULL,
                    solicitation_number TEXT,
                    title TEXT,
                    description TEXT,
                    agency TEXT,
                    sub_agency TEXT,
                    office TEXT,
                    notice_type TEXT,
                    posted_date TEXT,
                    response_deadline TEXT,
                    archive_date TEXT,
                    naics TEXT,
                    psc TEXT,
                    set_aside_code TEXT,
                    set_aside_description TEXT,
                    place_of_performance_json TEXT,
                    contacts_json TEXT,
                    sam_link TEXT,
                    resource_links_json TEXT,
                    attachment_metadata_json TEXT,
                    first_seen TEXT NOT NULL,
                    last_seen TEXT NOT NULL,
                    last_changed TEXT,
                    active_state TEXT,
                    source_payload_hash TEXT,
                    normalized_content_hash TEXT,
                    source_snapshot_json TEXT,
                    capability_lane TEXT
                );

                CREATE TABLE IF NOT EXISTS opportunity_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
                    scan_run_id INTEGER NOT NULL REFERENCES scan_runs(id) ON DELETE CASCADE,
                    overall_score INTEGER NOT NULL,
                    recommendation TEXT NOT NULL,
                    pursuit_model TEXT NOT NULL,
                    likely_value_band TEXT,
                    bid_effort TEXT,
                    delivery_complexity TEXT,
                    working_capital_pressure TEXT,
                    component_scores_json TEXT NOT NULL,
                    reasons_json TEXT NOT NULL,
                    blockers_json TEXT NOT NULL,
                    risks_json TEXT NOT NULL,
                    ai_summary TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS changes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
                    scan_run_id INTEGER NOT NULL REFERENCES scan_runs(id) ON DELETE CASCADE,
                    change_type TEXT NOT NULL,
                    field_name TEXT,
                    old_value TEXT,
                    new_value TEXT,
                    detected_at TEXT NOT NULL,
                    summary TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS watchlist (
                    opportunity_id INTEGER PRIMARY KEY REFERENCES opportunities(id) ON DELETE CASCADE,
                    state TEXT NOT NULL DEFAULT 'New',
                    priority TEXT NOT NULL DEFAULT 'Normal',
                    owner TEXT,
                    notes TEXT,
                    next_action TEXT,
                    next_action_date TEXT,
                    partner_need TEXT,
                    governance_tg_ref TEXT,
                    manual_recommendation TEXT,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_run_id INTEGER REFERENCES scan_runs(id) ON DELETE SET NULL,
                    report_type TEXT NOT NULL,
                    path TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS email_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_run_id INTEGER REFERENCES scan_runs(id) ON DELETE SET NULL,
                    kind TEXT NOT NULL,
                    status TEXT NOT NULL,
                    to_address TEXT,
                    subject TEXT,
                    error_message TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS operational_errors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_run_id INTEGER REFERENCES scan_runs(id) ON DELETE SET NULL,
                    component TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    context_json TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS ai_reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
                    normalized_content_hash TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    model TEXT NOT NULL,
                    review_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(opportunity_id, normalized_content_hash, provider, model)
                );
                """
            )
            current = conn.execute("SELECT MAX(version) AS version FROM schema_version").fetchone()["version"]
            self._migrate(conn, current or 0)

    def _migrate(self, conn: sqlite3.Connection, current_version: int) -> None:
        score_columns = {row["name"] for row in conn.execute("PRAGMA table_info(opportunity_scores)").fetchall()}
        additions = {
            "alignment_model_version": "TEXT",
            "evaluation_timestamp": "TEXT",
            "rule_hash": "TEXT",
            "matched_capabilities_json": "TEXT",
            "eligibility_status": "TEXT",
            "next_action": "TEXT",
        }
        for column, column_type in additions.items():
            if column not in score_columns:
                conn.execute(f"ALTER TABLE opportunity_scores ADD COLUMN {column} {column_type}")

        if current_version < SCHEMA_VERSION:
            conn.execute(
                "INSERT INTO schema_version(version, applied_at) VALUES (?, ?)",
                (SCHEMA_VERSION, utc_now()),
            )

    def start_scan_run(self, days_back: int) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO scan_runs(started_at, status, days_back, created_at)
                VALUES (?, 'running', ?, ?)
                """,
                (utc_now(), days_back, utc_now()),
            )
            return int(cur.lastrowid)

    def finish_scan_run(self, scan_run_id: int, **values: Any) -> None:
        allowed = {
            "status",
            "exit_code",
            "total_queries",
            "failed_queries",
            "total_records",
            "unique_opportunities",
            "new_count",
            "changed_count",
            "watched_changes",
            "high_priority_count",
            "review_count",
            "teaming_count",
            "skipped_count",
            "report_dir",
            "error_summary",
            "duration_seconds",
            "request_count",
        }
        assignments = ["completed_at = ?"]
        params: List[Any] = [utc_now()]
        for key, value in values.items():
            if key in allowed:
                assignments.append(f"{key} = ?")
                params.append(value)
        params.append(scan_run_id)
        with self.connect() as conn:
            conn.execute(f"UPDATE scan_runs SET {', '.join(assignments)} WHERE id = ?", params)

    def add_query_run(
        self,
        scan_run_id: int,
        naics: str,
        status: str,
        result_count: int,
        request_count: int,
        error_message: str = "",
    ) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO query_runs(scan_run_id, naics, status, result_count, request_count, error_message, started_at, completed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (scan_run_id, naics, status, result_count, request_count, error_message, utc_now(), utc_now()),
            )

    def get_opportunity_by_notice_id(self, notice_id: str) -> Optional[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM opportunities WHERE notice_id = ?", (notice_id,)).fetchone()

    def upsert_opportunity(self, opp: NormalizedOpportunity, scan_run_id: int) -> tuple[int, bool, List[Dict[str, str]]]:
        existing = self.get_opportunity_by_notice_id(opp.notice_id)
        now = utc_now()
        changes: List[Dict[str, str]] = []
        is_new = existing is None

        if existing is not None:
            changes = self._detect_changes(existing, opp)

        with self.connect() as conn:
            if existing is None:
                cur = conn.execute(
                    """
                    INSERT INTO opportunities(
                        notice_id, fallback_key, solicitation_number, title, description, agency, sub_agency, office,
                        notice_type, posted_date, response_deadline, archive_date, naics, psc, set_aside_code,
                        set_aside_description, place_of_performance_json, contacts_json, sam_link, resource_links_json,
                        attachment_metadata_json, first_seen, last_seen, last_changed, active_state,
                        source_payload_hash, normalized_content_hash, source_snapshot_json, capability_lane
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    self._opportunity_params(opp, first_seen=now, last_seen=now, last_changed=now),
                )
                opportunity_id = int(cur.lastrowid)
                changes.append(
                    {
                        "change_type": "new_opportunity",
                        "field_name": "",
                        "old_value": "",
                        "new_value": opp.title,
                        "summary": "New opportunity detected",
                    }
                )
            else:
                opportunity_id = int(existing["id"])
                last_changed = now if changes else existing["last_changed"]
                conn.execute(
                    """
                    UPDATE opportunities
                    SET fallback_key = ?, solicitation_number = ?, title = ?, description = ?, agency = ?,
                        sub_agency = ?, office = ?, notice_type = ?, posted_date = ?, response_deadline = ?,
                        archive_date = ?, naics = ?, psc = ?, set_aside_code = ?, set_aside_description = ?,
                        place_of_performance_json = ?, contacts_json = ?, sam_link = ?, resource_links_json = ?,
                        attachment_metadata_json = ?, last_seen = ?, last_changed = ?, active_state = ?,
                        source_payload_hash = ?, normalized_content_hash = ?, source_snapshot_json = ?, capability_lane = ?
                    WHERE id = ?
                    """,
                    self._opportunity_params(opp, first_seen="", last_seen=now, last_changed=last_changed, update=True)
                    + (opportunity_id,),
                )

            for change in changes:
                conn.execute(
                    """
                    INSERT INTO changes(opportunity_id, scan_run_id, change_type, field_name, old_value, new_value, detected_at, summary)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        opportunity_id,
                        scan_run_id,
                        change["change_type"],
                        change.get("field_name", ""),
                        change.get("old_value", ""),
                        change.get("new_value", ""),
                        now,
                        change["summary"],
                    ),
                )
            return opportunity_id, is_new, changes

    def _opportunity_params(
        self,
        opp: NormalizedOpportunity,
        first_seen: str,
        last_seen: str,
        last_changed: str,
        update: bool = False,
    ) -> tuple[Any, ...]:
        common = (
            opp.fallback_key,
            opp.solicitation_number,
            opp.title,
            opp.description,
            opp.agency,
            opp.sub_agency,
            opp.office,
            opp.notice_type,
            opp.posted_date,
            opp.response_deadline,
            opp.archive_date,
            opp.naics,
            opp.psc,
            opp.set_aside_code,
            opp.set_aside_description,
            _json(opp.place_of_performance),
            _json(opp.contacts),
            opp.sam_link,
            _json(opp.resource_links),
            _json(opp.attachment_metadata),
            last_seen,
            last_changed,
            opp.active_state,
            opp.source_payload_hash,
            opp.normalized_content_hash,
            _json(opp.source_snapshot),
            opp.capability_lane,
        )
        if update:
            return common
        return (
            opp.notice_id,
            opp.fallback_key,
            opp.solicitation_number,
            opp.title,
            opp.description,
            opp.agency,
            opp.sub_agency,
            opp.office,
            opp.notice_type,
            opp.posted_date,
            opp.response_deadline,
            opp.archive_date,
            opp.naics,
            opp.psc,
            opp.set_aside_code,
            opp.set_aside_description,
            _json(opp.place_of_performance),
            _json(opp.contacts),
            opp.sam_link,
            _json(opp.resource_links),
            _json(opp.attachment_metadata),
            first_seen,
            last_seen,
            last_changed,
            opp.active_state,
            opp.source_payload_hash,
            opp.normalized_content_hash,
            _json(opp.source_snapshot),
            opp.capability_lane,
        )

    def _detect_changes(self, row: sqlite3.Row, opp: NormalizedOpportunity) -> List[Dict[str, str]]:
        if row["normalized_content_hash"] == opp.normalized_content_hash:
            return []
        fields = [
            ("response_deadline", "changed_response_deadline", "Response deadline changed"),
            ("set_aside_code", "changed_set_aside", "Set-aside changed"),
            ("set_aside_description", "changed_set_aside", "Set-aside description changed"),
            ("naics", "changed_naics", "NAICS changed"),
            ("notice_type", "changed_notice_type", "Notice type changed"),
            ("description", "changed_description", "Description changed"),
            ("active_state", "status_change", "Active/archive state changed"),
            ("archive_date", "status_change", "Archive date changed"),
            ("resource_links_json", "new_resource_or_attachment", "Resource links changed"),
            ("attachment_metadata_json", "new_resource_or_attachment", "Attachment metadata changed"),
        ]
        current = {
            "response_deadline": opp.response_deadline,
            "set_aside_code": opp.set_aside_code,
            "set_aside_description": opp.set_aside_description,
            "naics": opp.naics,
            "notice_type": opp.notice_type,
            "description": opp.description,
            "active_state": opp.active_state,
            "archive_date": opp.archive_date,
            "resource_links_json": _json(opp.resource_links),
            "attachment_metadata_json": _json(opp.attachment_metadata),
        }
        changes = []
        for field, change_type, summary in fields:
            old_value = row[field] or ""
            new_value = current[field] or ""
            if old_value != new_value:
                changes.append(
                    {
                        "change_type": change_type,
                        "field_name": field,
                        "old_value": old_value[:2000],
                        "new_value": new_value[:2000],
                        "summary": summary,
                    }
                )
        if not changes:
            changes.append(
                {
                    "change_type": "amendment",
                    "field_name": "normalized_content_hash",
                    "old_value": row["normalized_content_hash"] or "",
                    "new_value": opp.normalized_content_hash,
                    "summary": "Material normalized content changed",
                }
            )
        return changes

    def add_score(self, opportunity_id: int, scan_run_id: int, score: ScoreResult) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO opportunity_scores(
                    opportunity_id, scan_run_id, overall_score, recommendation, pursuit_model,
                    likely_value_band, bid_effort, delivery_complexity, working_capital_pressure,
                    component_scores_json, reasons_json, blockers_json, risks_json, ai_summary,
                    alignment_model_version, evaluation_timestamp, rule_hash, matched_capabilities_json,
                    eligibility_status, next_action, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    opportunity_id,
                    scan_run_id,
                    score.overall_score,
                    score.recommendation,
                    score.pursuit_model,
                    score.likely_value_band,
                    score.bid_effort,
                    score.delivery_complexity,
                    score.working_capital_pressure,
                    _json(score.component_scores),
                    _json(score.reasons),
                    _json(score.blockers),
                    _json(score.risks),
                    score.ai_summary,
                    score.alignment_model_version,
                    score.evaluation_timestamp,
                    score.rule_hash,
                    _json(score.matched_capabilities),
                    score.eligibility_status,
                    score.next_action,
                    utc_now(),
                ),
            )

    def add_report(self, scan_run_id: int, report_type: str, path: Path) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO reports(scan_run_id, report_type, path, created_at) VALUES (?, ?, ?, ?)",
                (scan_run_id, report_type, str(path), utc_now()),
            )

    def record_email(self, scan_run_id: Optional[int], kind: str, status: str, to_address: str, subject: str, error: str = "") -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO email_history(scan_run_id, kind, status, to_address, subject, error_message, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (scan_run_id, kind, status, to_address, subject, error, utc_now()),
            )

    def record_error(self, scan_run_id: Optional[int], component: str, severity: str, message: str, context: Any = None) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO operational_errors(scan_run_id, component, severity, message, context_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (scan_run_id, component, severity, message, _json(context or {}), utc_now()),
            )

    def latest_scan(self) -> Optional[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM scan_runs ORDER BY id DESC LIMIT 1").fetchone()

    def latest_successful_scan(self) -> Optional[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM scan_runs WHERE status = 'success' ORDER BY id DESC LIMIT 1").fetchone()

    def list_opportunities(self, filters: Dict[str, Any], limit: int = 50, offset: int = 0) -> List[sqlite3.Row]:
        where = []
        params: List[Any] = []
        if filters.get("recommendation"):
            where.append("s.recommendation = ?")
            params.append(filters["recommendation"])
        if filters.get("lane"):
            where.append("o.capability_lane = ?")
            params.append(filters["lane"])
        if filters.get("naics"):
            where.append("o.naics = ?")
            params.append(filters["naics"])
        if filters.get("agency"):
            where.append("o.agency LIKE ?")
            params.append(f"%{filters['agency']}%")
        if filters.get("q"):
            where.append("(o.title LIKE ? OR o.description LIKE ? OR o.agency LIKE ?)")
            term = f"%{filters['q']}%"
            params.extend([term, term, term])
        if filters.get("watched") == "1":
            where.append("w.opportunity_id IS NOT NULL")
        if filters.get("active") == "1":
            where.append("o.active_state = 'active'")
        if filters.get("min_score"):
            where.append("s.overall_score >= ?")
            params.append(int(filters["min_score"]))
        clause = "WHERE " + " AND ".join(where) if where else ""
        params.extend([limit, offset])
        with self.connect() as conn:
            return conn.execute(
                f"""
                SELECT o.*, s.overall_score, s.recommendation, s.pursuit_model, s.reasons_json,
                       s.alignment_model_version, s.eligibility_status, s.next_action,
                       s.matched_capabilities_json,
                       w.state AS watch_state, w.priority AS watch_priority
                FROM opportunities o
                LEFT JOIN opportunity_scores s ON s.id = (
                    SELECT id FROM opportunity_scores WHERE opportunity_id = o.id ORDER BY id DESC LIMIT 1
                )
                LEFT JOIN watchlist w ON w.opportunity_id = o.id
                {clause}
                ORDER BY COALESCE(s.overall_score, 0) DESC, o.response_deadline ASC
                LIMIT ? OFFSET ?
                """,
                params,
            ).fetchall()

    def get_opportunity_detail(self, opportunity_id: int) -> Optional[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                """
                SELECT o.*, s.overall_score, s.recommendation, s.pursuit_model, s.component_scores_json,
                       s.reasons_json, s.blockers_json, s.risks_json, s.likely_value_band,
                       s.bid_effort, s.delivery_complexity, s.working_capital_pressure, s.ai_summary,
                       s.alignment_model_version, s.evaluation_timestamp, s.rule_hash,
                       s.matched_capabilities_json, s.eligibility_status, s.next_action,
                       w.state AS watch_state, w.priority AS watch_priority, w.owner, w.notes,
                       w.next_action, w.next_action_date, w.partner_need, w.governance_tg_ref,
                       w.manual_recommendation
                FROM opportunities o
                LEFT JOIN opportunity_scores s ON s.id = (
                    SELECT id FROM opportunity_scores WHERE opportunity_id = o.id ORDER BY id DESC LIMIT 1
                )
                LEFT JOIN watchlist w ON w.opportunity_id = o.id
                WHERE o.id = ?
                """,
                (opportunity_id,),
            ).fetchone()

    def list_changes(self, limit: int = 100) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                """
                SELECT c.*, o.title, o.notice_id, o.sam_link
                FROM changes c
                JOIN opportunities o ON o.id = c.opportunity_id
                ORDER BY c.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

    def list_scan_runs(self, limit: int = 50) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM scan_runs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

    def list_reports(self, limit: int = 100) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM reports ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

    def get_report(self, report_id: int) -> Optional[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()

    def list_watchlist(self) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                """
                SELECT w.*, o.title, o.agency, o.response_deadline, o.sam_link, s.overall_score, s.recommendation
                FROM watchlist w
                JOIN opportunities o ON o.id = w.opportunity_id
                LEFT JOIN opportunity_scores s ON s.id = (
                    SELECT id FROM opportunity_scores WHERE opportunity_id = o.id ORDER BY id DESC LIMIT 1
                )
                ORDER BY w.updated_at DESC
                """
            ).fetchall()

    def update_watchlist(self, opportunity_id: int, values: Dict[str, str]) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO watchlist(
                    opportunity_id, state, priority, owner, notes, next_action, next_action_date,
                    partner_need, governance_tg_ref, manual_recommendation, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(opportunity_id) DO UPDATE SET
                    state = excluded.state,
                    priority = excluded.priority,
                    owner = excluded.owner,
                    notes = excluded.notes,
                    next_action = excluded.next_action,
                    next_action_date = excluded.next_action_date,
                    partner_need = excluded.partner_need,
                    governance_tg_ref = excluded.governance_tg_ref,
                    manual_recommendation = excluded.manual_recommendation,
                    updated_at = excluded.updated_at
                """,
                (
                    opportunity_id,
                    values.get("state", "New"),
                    values.get("priority", "Normal"),
                    values.get("owner", ""),
                    values.get("notes", ""),
                    values.get("next_action", ""),
                    values.get("next_action_date", ""),
                    values.get("partner_need", ""),
                    values.get("governance_tg_ref", ""),
                    values.get("manual_recommendation", ""),
                    utc_now(),
                ),
            )

    def market_stats(self) -> Dict[str, List[sqlite3.Row]]:
        with self.connect() as conn:
            return {
                "by_month": conn.execute(
                    "SELECT substr(first_seen, 1, 7) AS label, COUNT(*) AS count FROM opportunities GROUP BY label ORDER BY label"
                ).fetchall(),
                "by_naics": conn.execute(
                    "SELECT naics AS label, COUNT(*) AS count FROM opportunities GROUP BY naics ORDER BY count DESC"
                ).fetchall(),
                "by_lane": conn.execute(
                    "SELECT capability_lane AS label, COUNT(*) AS count FROM opportunities GROUP BY capability_lane ORDER BY count DESC"
                ).fetchall(),
                "by_agency": conn.execute(
                    "SELECT agency AS label, COUNT(*) AS count FROM opportunities GROUP BY agency ORDER BY count DESC LIMIT 20"
                ).fetchall(),
                "by_recommendation": conn.execute(
                    """
                    SELECT recommendation AS label, COUNT(*) AS count
                    FROM opportunity_scores
                    WHERE id IN (SELECT MAX(id) FROM opportunity_scores GROUP BY opportunity_id)
                    GROUP BY recommendation ORDER BY count DESC
                    """
                ).fetchall(),
            }

    def health(self) -> Dict[str, Any]:
        with self.connect() as conn:
            conn.execute("SELECT 1").fetchone()
            version = conn.execute("SELECT MAX(version) AS version FROM schema_version").fetchone()["version"]
            latest_report = conn.execute("SELECT path FROM reports ORDER BY id DESC LIMIT 1").fetchone()
            latest_error = conn.execute("SELECT message FROM operational_errors ORDER BY id DESC LIMIT 1").fetchone()
        return {
            "database": "ok",
            "schema_version": version,
            "latest_report": latest_report["path"] if latest_report else "",
            "latest_error": latest_error["message"] if latest_error else "",
        }
