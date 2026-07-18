from __future__ import annotations

from collections import Counter
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from .db import json_text, new_id, utc_now

if TYPE_CHECKING:
    from .repository import Repository


class OpportunityOperations:
    def __init__(self, repository: "Repository"):
        self.repo = repository

    def compare(self, organization_id: str, opportunity_ids: list[str]) -> list[dict[str, Any]]:
        output = []
        for opportunity_id in list(dict.fromkeys(opportunity_ids))[:4]:
            opportunity = self.repo.opportunity(opportunity_id)
            evaluation = self.repo.latest_evaluation(organization_id, opportunity_id)
            if not opportunity or not evaluation:
                continue
            requirements = self.repo.requirements(opportunity_id)
            output.append({
                "opportunity": opportunity,
                "evaluation": evaluation,
                "requirements": requirements,
                "mandatory_count": sum(bool(item["mandatory"]) for item in requirements),
                "missing_count": sum(gap.status == "missing" for gap in evaluation.capability_gaps),
                "pursuit_effort": self._effort(evaluation, requirements),
            })
        return output

    @staticmethod
    def _effort(evaluation, requirements: list[dict[str, Any]]) -> str:
        burden = len(requirements) + 3 * len(evaluation.hard_blockers) + 2 * sum(gap.status == "missing" for gap in evaluation.capability_gaps)
        return "High" if burden >= 14 else "Medium" if burden >= 8 else "Low"

    def analytics(self, context: dict[str, Any]) -> dict[str, Any]:
        items = self.repo.list_opportunities(context["organization_id"])
        decisions = [item["decision"] for item in items if item["decision"]]
        evaluations = [item["evaluation"] for item in items if item["evaluation"]]
        gap_counts = Counter(gap.capability for evaluation in evaluations for gap in evaluation.capability_gaps if gap.status == "missing")
        blocker_counts = Counter(blocker for evaluation in evaluations for blocker in evaluation.hard_blockers)
        agency_counts = Counter(item["opportunity"].agency for item in items if item["decision"])
        pursuits = self.repo.list_pursuits(context)
        return {
            "reviewed": len(decisions),
            "passed": sum(item["action"] == "PASS" for item in decisions),
            "pursued": sum(item["action"] == "PURSUE" for item in decisions),
            "teamed": sum(item["action"] == "TEAM_UP" for item in decisions),
            "active_pursuits": len([item for item in pursuits if item["status"] not in {"lost", "withdrawn", "no-go"}]),
            "common_gaps": gap_counts.most_common(5),
            "common_blockers": blocker_counts.most_common(5),
            "agencies": agency_counts.most_common(5),
            "source_freshness": self.repo.source_health(),
            "win_probability_available": False,
        }

    def search(self, context: dict[str, Any], query: str) -> dict[str, list[dict[str, Any]]]:
        query = query.strip()[:240]
        lowered = query.lower()
        opportunity_filters: dict[str, str] = {"keyword": query}
        if "grant" in lowered:
            opportunity_filters = {"kind": "grant", "keyword": self._remove_terms(query, ["grants", "grant", "closing this month"])}
        elif "contract" in lowered:
            opportunity_filters = {"kind": "contract", "keyword": self._remove_terms(query, ["contracts", "contract"])}
        if "cybersecurity" in lowered:
            opportunity_filters["keyword"] = "cyber"
        items = self.repo.list_opportunities(context["organization_id"], **opportunity_filters)
        if "closing this month" in lowered:
            today = date.today()
            items = [item for item in items if self._same_month(item["opportunity"].close_date, today)]
        profiles = self.repo.list_profiles(exclude_organization_id=context["organization_id"], keyword="React" if "react" in lowered else query)
        pursuits = [item for item in self.repo.list_pursuits(context) if not query or query.lower() in json_text(item).lower()]
        if "unresolved blocker" in lowered:
            pursuits = [item for item in self.repo.list_pursuits(context) if self.repo.pursuit(context, item["id"])["remaining_gaps"]]
        requirements = [dict(row) for row in self.repo.db.all(
            """SELECT r.*,o.title opportunity_title FROM opportunity_requirements r JOIN opportunities o ON o.id=r.opportunity_id
               WHERE r.active=1 AND (lower(r.requirement_text) LIKE ? OR lower(r.normalized_name) LIKE ?) ORDER BY o.title LIMIT 30""",
            (f"%{query.lower()}%", f"%{query.lower()}%"),
        )] if query else []
        tasks = [dict(row) for row in self.repo.db.all(
            """SELECT t.*,p.title pursuit_title FROM pursuit_tasks t JOIN pursuits p ON p.id=t.pursuit_id
               WHERE p.organization_id=? AND lower(t.title) LIKE ? ORDER BY t.created_at DESC LIMIT 30""",
            (context["organization_id"], f"%{query.lower()}%"),
        )] if query else []
        return {"opportunities": items[:30], "profiles": profiles[:20], "pursuits": pursuits[:20], "requirements": requirements, "tasks": tasks}

    @staticmethod
    def _remove_terms(query: str, terms: list[str]) -> str:
        output = query
        for term in terms:
            output = output.lower().replace(term, "")
        return output.strip()

    @staticmethod
    def _same_month(value: str, today: date) -> bool:
        try:
            parsed = datetime.fromisoformat(value[:10]).date()
            return parsed.year == today.year and parsed.month == today.month
        except (TypeError, ValueError):
            return False

    def preference_profile(self, context: dict[str, Any]) -> dict[str, Any]:
        rows = self.repo.db.all(
            """SELECT d.action,d.created_at,o.kind,o.agency FROM decisions d JOIN opportunities o ON o.id=d.opportunity_id
               WHERE d.organization_id=? ORDER BY d.created_at DESC""", (context["organization_id"],),
        )
        support = [dict(row) for row in rows]
        positive = [row for row in support if row["action"] in {"SAVE", "REVIEW", "PURSUE", "TEAM_UP"}]
        inferred = {
            "agencies": Counter(row["agency"] for row in positive).most_common(5),
            "opportunity_types": Counter(row["kind"] for row in positive).most_common(5),
            "signal_count": len(support),
            "applied_score_influence": "None until explicitly confirmed; eligibility and hard gates always override preference.",
        }
        confidence = min(80, len(support) * 8)
        row = self.repo.db.one("SELECT explicit_json FROM preference_profiles WHERE organization_id=?", (context["organization_id"],))
        explicit = {} if not row else self.repo._load_public(row["explicit_json"])
        self.repo.db.execute(
            """INSERT INTO preference_profiles(organization_id,explicit_json,inferred_json,support_json,confidence,updated_at)
               VALUES(?,?,?,?,?,?) ON CONFLICT(organization_id) DO UPDATE SET inferred_json=excluded.inferred_json,
               support_json=excluded.support_json,confidence=excluded.confidence,updated_at=excluded.updated_at""",
            (context["organization_id"], json_text(explicit), json_text(inferred), json_text(support), confidence, utc_now()),
        )
        return {"explicit": explicit, "inferred": inferred, "support": support, "confidence": confidence}

    def create_capture_brief(self, context: dict[str, Any], pursuit_id: str) -> dict[str, Any]:
        pursuit = self.repo.pursuit(context, pursuit_id)
        if not pursuit:
            raise PermissionError("Pursuit is outside this organization")
        opportunity = pursuit["opportunity"]
        evaluation = pursuit["evaluation"]
        requirements = pursuit["requirements"]
        lines = [
            f"# Capture Brief: {opportunity['title']}", "",
            "> Human-reviewed decision support. This is not a proposal or submission.", "",
            "## Opportunity", f"- Agency: {opportunity['agency']}", f"- Deadline: {opportunity.get('close_date') or 'Unknown'}",
            f"- Source: {opportunity.get('source')} / {opportunity.get('source_id')}", "",
            "## Decision", f"- Recommendation: {evaluation.get('recommendation', 'UNKNOWN')}",
            f"- Fit: {evaluation.get('fit_score', 0)}", f"- Confidence: {evaluation.get('confidence_score', 0)}",
            f"- Readiness: {evaluation.get('readiness_score', 0)}", f"- Human state: {pursuit['status']}", "",
            "## Requirements",
        ]
        for item in requirements:
            lines.append(f"- [{item['status']}] {item['requirement_text']} (source: {item['source_location']})")
        lines.extend(["", "## Risks"])
        for risk in pursuit["risks"]:
            lines.append(f"- {risk['risk']} | {risk['likelihood']} likelihood / {risk['impact']} impact")
        lines.extend(["", "## Recommended actions"])
        for action in evaluation.get("recommended_actions", [evaluation.get("recommended_next_action", "Review source evidence.")]):
            lines.append(f"- {action}")
        evidence = [{"requirement_id": item["requirement_id"], "source_location": item["source_location"], "source_passage": item["source_passage"]} for item in requirements]
        brief_id = new_id("brief")
        self.repo.db.execute(
            "INSERT INTO capture_briefs(id,pursuit_id,content_markdown,evidence_json,generated_by,human_approved,created_at) VALUES(?,?,?,?,\'deterministic-evidence-template\',0,?)",
            (brief_id, pursuit_id, "\n".join(lines), json_text(evidence), utc_now()),
        )
        self.repo.db.audit("capture_brief.created", "capture_brief", brief_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"pursuit_id": pursuit_id, "evidence_count": len(evidence)}, source="contextual-assistance", rule_version="capture-brief-1.0")
        return {"id": brief_id, "content_markdown": "\n".join(lines), "evidence": evidence, "human_approved": False}
