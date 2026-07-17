from __future__ import annotations

from datetime import date, datetime
from typing import Any


FIELD_POSITIONS = {
    "near": ((69, 35), (76, 46), (70, 68), (50, 77), (38, 72), (25, 60), (18, 39), (40, 28)),
    "mid": ((66, 29), (84, 43), (78, 69), (61, 81), (34, 80), (17, 65), (17, 35), (35, 20)),
    "far": ((82, 23), (89, 40), (84, 74), (64, 87), (30, 87), (12, 70), (12, 30), (30, 13)),
}
FIELD_DISTANCES = {"near": 28, "mid": 36, "far": 44}


def _days_until(value: str, today: date) -> int | None:
    if not value:
        return None
    try:
        return (datetime.fromisoformat(value[:10]).date() - today).days
    except ValueError:
        return None


def build_field_nodes(items: list[dict[str, Any]], *, today: date | None = None) -> list[dict[str, Any]]:
    """Build ordinal, deterministic presentation geometry from persisted evaluations."""
    today = today or date.today()
    ordered = sorted(items, key=lambda item: item["opportunity"].id)
    nodes: list[dict[str, Any]] = []
    for index, item in enumerate(ordered):
        opportunity = item["opportunity"]
        evaluation = item.get("evaluation")
        decision = item.get("decision") or {}
        fit = evaluation.fit_score if evaluation else 0
        confidence = evaluation.confidence_score if evaluation else 0
        proximity = "near" if fit >= 70 else "mid" if fit >= 45 else "far"
        x, y = FIELD_POSITIONS[proximity][index % len(FIELD_POSITIONS[proximity])]
        deadline_days = _days_until(opportunity.close_date, today)
        gaps = [gap for gap in evaluation.capability_gaps if gap.status == "missing"] if evaluation else []
        satisfied = [gap for gap in evaluation.capability_gaps if gap.status == "satisfied"] if evaluation else []
        nodes.append({
            **item,
            "x": x,
            "y": y,
            "fit": fit,
            "confidence": confidence,
            "fit_tenth": max(0, min(10, fit // 10)),
            "confidence_tenth": max(0, min(10, confidence // 10)),
            "proximity": proximity,
            "position": index % len(FIELD_POSITIONS[proximity]),
            "distance": FIELD_DISTANCES[proximity],
            "deadline_days": deadline_days,
            "urgent": deadline_days is not None and 0 <= deadline_days <= 30,
            "blocked": bool(evaluation and evaluation.hard_blockers),
            "uncertain": confidence < 60,
            "decision_action": decision.get("action", ""),
            "missing_gaps": gaps,
            "satisfied_gaps": satisfied,
            "state": _node_state(decision.get("action", ""), bool(evaluation and evaluation.hard_blockers)),
        })
    return nodes


def select_field_signal(nodes: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not nodes:
        return None
    teamable = [node for node in nodes if node.get("evaluation") and node["evaluation"].recommendation.value == "TEAM"]
    pool = teamable or nodes
    return max(pool, key=lambda node: (node["fit"], node["confidence"], node["opportunity"].id))


def _node_state(action: str, blocked: bool) -> str:
    if blocked:
        return "blocked"
    return {
        "PASS": "receded",
        "SAVE": "anchored",
        "REVIEW": "pinned",
        "PURSUE": "mission",
        "TEAM_UP": "bridging",
    }.get(action, "available")
