from __future__ import annotations


CONNECTION_TRANSITIONS = {
    "pending": {"accepted", "declined", "withdrawn", "expired"},
    "accepted": {"converted-to-pursuit"},
    "declined": set(), "withdrawn": set(), "expired": set(), "converted-to-pursuit": set(),
}

PURSUIT_TRANSITIONS = {
    "DISCOVERY": {"ELIGIBILITY_REVIEW", "WITHDRAWN"},
    "ELIGIBILITY_REVIEW": {"TEAMING", "REQUIREMENTS_REVIEW", "NO_GO", "WITHDRAWN"},
    "TEAMING": {"REQUIREMENTS_REVIEW", "NO_GO", "WITHDRAWN"},
    "REQUIREMENTS_REVIEW": {"GO_NO_GO", "TEAMING", "WITHDRAWN"},
    "GO_NO_GO": {"GO", "NO_GO", "WITHDRAWN"},
    "GO": {"PREPARATION", "WITHDRAWN"},
    "NO_GO": set(),
    "PREPARATION": {"READY", "WITHDRAWN"},
    "READY": {"SUBMITTED", "PREPARATION", "WITHDRAWN"},
    "SUBMITTED": {"AWARDED", "LOST", "WITHDRAWN"},
    "AWARDED": set(), "LOST": set(), "WITHDRAWN": set(),
}

SBA_TRANSITIONS = {
    "DISCOVERED": {"ELIGIBILITY_REVIEW", "DECLINED"},
    "ELIGIBILITY_REVIEW": {"DOCUMENTATION_NEEDED", "READY_TO_ENGAGE", "INELIGIBLE", "DECLINED"},
    "DOCUMENTATION_NEEDED": {"READY_TO_ENGAGE", "INELIGIBLE", "DECLINED"},
    "READY_TO_ENGAGE": {"IN_PROGRESS", "DECLINED"},
    "IN_PROGRESS": {"COMPLETED", "DECLINED"},
    "COMPLETED": set(), "DECLINED": set(), "INELIGIBLE": set(),
}

REQUIREMENT_STATES = {"unreviewed", "understood", "satisfied", "partially satisfied", "blocked", "unknown", "not applicable"}


def require_transition(machine: dict[str, set[str]], current: str, target: str) -> None:
    if target == current:
        return
    if target not in machine.get(current, set()):
        raise ValueError(f"Invalid transition from {current} to {target}")
