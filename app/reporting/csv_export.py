from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Dict, Iterable, List


def write_csv_report(path: Path, opportunities: Iterable[Dict[str, Any]]) -> Path:
    rows = list(opportunities)
    fieldnames = [
        "notice_id",
        "solicitation_number",
        "title",
        "agency",
        "notice_type",
        "posted_date",
        "response_deadline",
        "naics",
        "psc",
        "set_aside",
        "capability_lane",
        "overall_score",
        "recommendation",
        "pursuit_model",
        "alignment_model_version",
        "rule_hash",
        "eligibility_status",
        "matched_capabilities",
        "next_action",
        "likely_value_band",
        "bid_effort",
        "delivery_complexity",
        "working_capital_pressure",
        "sam_link",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return path
