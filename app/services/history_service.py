from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from ..database import Database


class HistoryService:
    def __init__(self, db: Database):
        self.db = db

    def export_handoff_package(self, opportunity_id: int, output_dir: Path) -> Path:
        detail = self.db.get_opportunity_detail(opportunity_id)
        if detail is None:
            raise ValueError(f"Opportunity {opportunity_id} was not found.")
        changes = [
            dict(row)
            for row in self.db.list_changes(500)
            if int(row["opportunity_id"]) == opportunity_id
        ]
        output_dir.mkdir(parents=True, exist_ok=True)
        opportunity = dict(detail)
        files = {
            "opportunity.json": opportunity,
            "resources.json": json.loads(opportunity.get("resource_links_json") or "[]"),
            "score.json": {
                "overall_score": opportunity.get("overall_score"),
                "recommendation": opportunity.get("recommendation"),
                "pursuit_model": opportunity.get("pursuit_model"),
                "component_scores": json.loads(opportunity.get("component_scores_json") or "{}"),
                "reasons": json.loads(opportunity.get("reasons_json") or "[]"),
                "blockers": json.loads(opportunity.get("blockers_json") or "[]"),
                "risks": json.loads(opportunity.get("risks_json") or "[]"),
            },
            "change_history.json": changes,
        }
        for name, payload in files.items():
            (output_dir / name).write_text(json.dumps(payload, ensure_ascii=True, indent=2, default=str), encoding="utf-8")
        (output_dir / "summary.md").write_text(
            f"# {opportunity.get('title')}\n\n"
            f"Agency: {opportunity.get('agency')}\n\n"
            f"Recommendation: {opportunity.get('recommendation')} ({opportunity.get('overall_score')})\n\n"
            f"SAM link: {opportunity.get('sam_link')}\n",
            encoding="utf-8",
        )
        (output_dir / "requirements.md").write_text(
            "# Requirements Notes\n\n"
            "This package contains source facts and deterministic CTG scoring. A human should review attachments before proposal work.\n",
            encoding="utf-8",
        )
        contacts = json.loads(opportunity.get("contacts_json") or "[]")
        lines = ["type,full_name,email,phone,title"]
        for contact in contacts:
            lines.append(
                ",".join(
                    str(contact.get(field, "")).replace(",", " ")
                    for field in ["type", "full_name", "email", "phone", "title"]
                )
            )
        (output_dir / "contacts.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return output_dir
