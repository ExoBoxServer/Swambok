from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class NormalizedOpportunity:
    notice_id: str
    fallback_key: str
    solicitation_number: str
    title: str
    description: str
    agency: str
    sub_agency: str
    office: str
    notice_type: str
    posted_date: str
    response_deadline: str
    archive_date: str
    naics: str
    psc: str
    set_aside_code: str
    set_aside_description: str
    place_of_performance: Dict[str, Any]
    contacts: List[Dict[str, Any]]
    sam_link: str
    resource_links: List[Dict[str, Any]]
    attachment_metadata: List[Dict[str, Any]]
    active_state: str
    source_payload_hash: str
    normalized_content_hash: str
    source_snapshot: Dict[str, Any]
    capability_lane: str = ""

    def as_db_dict(self) -> Dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class ScoreResult:
    overall_score: int
    recommendation: str
    pursuit_model: str
    component_scores: Dict[str, int]
    reasons: List[str] = field(default_factory=list)
    blockers: List[str] = field(default_factory=list)
    risks: List[str] = field(default_factory=list)
    likely_value_band: str = "Unknown"
    bid_effort: str = "Unknown"
    delivery_complexity: str = "Unknown"
    working_capital_pressure: str = "Unknown"
    ai_summary: str = ""
    alignment_model_version: str = "1.1"
    evaluation_timestamp: str = ""
    rule_hash: str = ""
    matched_capabilities: List[str] = field(default_factory=list)
    eligibility_status: str = ""
    next_action: str = ""


@dataclass
class QueryFetchResult:
    naics: str
    status: str
    records: List[Dict[str, Any]]
    request_count: int = 0
    error_message: str = ""
    duration_seconds: float = 0.0


@dataclass
class ScanOutcome:
    scan_run_id: int
    status: str
    exit_code: int
    report_dir: str
    total_records: int
    unique_opportunities: int
    new_count: int
    changed_count: int
    failed_queries: int
    high_priority_count: int
    review_count: int
    teaming_count: int
    skipped_count: int
    email_status: str = "not_sent"
    errors: List[str] = field(default_factory=list)
