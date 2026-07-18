from __future__ import annotations

from datetime import date, datetime
from typing import Any


FIELD_POSITIONS = {
    "near": ((69, 35), (76, 46), (70, 68), (50, 77), (38, 72), (25, 60), (18, 39), (40, 28)),
    "mid": ((66, 29), (84, 43), (78, 69), (61, 81), (34, 80), (17, 65), (17, 35), (35, 20)),
    "far": ((82, 23), (89, 40), (84, 74), (64, 87), (30, 87), (12, 70), (12, 30), (30, 13)),
}
FIELD_DISTANCES = {"near": 28, "mid": 36, "far": 44}
FIELD_MODES = (
    ("best-fit", "Best Fit"), ("urgent", "Urgent"), ("needs-team", "Needs a Team"), ("saved", "Saved"),
    ("active-pursuits", "Active Pursuits"), ("recently-changed", "Recently Changed"),
)

LANE_FIELD_MODES = {
    "PROCUREMENT": (("best-fit", "Best fit"), ("urgent", "Deadline pressure"), ("needs-team", "Needs a team"), ("set-aside", "Set-asides"), ("saved", "Saved"), ("active-pursuits", "Active pursuits"), ("recently-changed", "Amended")),
    "GRANT": (("best-fit", "Mission fit"), ("urgent", "Closing soon"), ("needs-team", "Partner required"), ("cost-share", "Cost share"), ("saved", "Saved"), ("active-pursuits", "Grant pursuits")),
    "SBA_PROGRAM": (("best-fit", "Readiness"), ("documentation", "Documentation needed"), ("certification", "Certifications"), ("financing", "Financing"), ("saved", "Saved"), ("active-pursuits", "Program workspaces")),
    "COLLABORATION": (("best-fit", "Best contribution"), ("available", "Available now"), ("needs-team", "Opportunity matches"), ("technical", "Technical specialists"), ("saved", "Saved"), ("active-pursuits", "Active teams")),
}


def field_modes_for_lane(lane: str) -> tuple[tuple[str, str], ...]:
    return LANE_FIELD_MODES.get(lane, FIELD_MODES)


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


def select_field_items(
    items: list[dict[str, Any]],
    mode: str,
    *,
    changed_ids: set[str] | None = None,
    pursuit_ids: set[str] | None = None,
    today: date | None = None,
    limit: int = 8,
) -> list[dict[str, Any]]:
    """Bound the spatial layer while keeping the complete list as the fallback."""
    changed_ids = changed_ids or set()
    pursuit_ids = pursuit_ids or set()
    today = today or date.today()
    selected = list(items)
    if mode == "urgent":
        selected = [item for item in selected if (days := _days_until(item["opportunity"].close_date, today)) is not None and 0 <= days <= 45]
        selected.sort(key=lambda item: (_days_until(item["opportunity"].close_date, today), item["opportunity"].id))
    elif mode == "needs-team":
        selected = [item for item in selected if item.get("evaluation") and item["evaluation"].recommendation.value == "TEAM"]
    elif mode == "grants":
        selected = [item for item in selected if item["opportunity"].family.value == "GRANT"]
    elif mode == "contracts":
        selected = [item for item in selected if item["opportunity"].family.value == "PROCUREMENT"]
    elif mode == "set-aside":
        selected = [item for item in selected if item["opportunity"].set_aside]
    elif mode == "cost-share":
        selected = [item for item in selected if item["opportunity"].cost_sharing]
    elif mode == "documentation":
        selected = [item for item in selected if item["opportunity"].documentation_requirements]
    elif mode == "certification":
        selected = [item for item in selected if item["opportunity"].subtype == "CERTIFICATION"]
    elif mode == "financing":
        selected = [item for item in selected if item["opportunity"].subtype == "FINANCING"]
    elif mode == "available":
        selected = [item for item in selected if item["opportunity"].status.lower() == "active"]
    elif mode == "technical":
        selected = [item for item in selected if item["opportunity"].subtype in {"INDEPENDENT_DEVELOPER", "TECHNICAL_SPECIALIST"}]
    elif mode == "saved":
        selected = [item for item in selected if item.get("decision") and item["decision"]["action"] == "SAVE"]
    elif mode == "active-pursuits":
        selected = [item for item in selected if item["opportunity"].id in pursuit_ids]
    elif mode == "recently-changed":
        selected = [item for item in selected if item["opportunity"].id in changed_ids]
    else:
        mode = "best-fit"
    if mode != "urgent":
        selected.sort(key=lambda item: (
            item["evaluation"].fit_score if item.get("evaluation") else -1,
            item["evaluation"].confidence_score if item.get("evaluation") else -1,
            item["opportunity"].id,
        ), reverse=True)
    return selected[:max(1, min(8, limit))]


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
