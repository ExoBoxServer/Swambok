from __future__ import annotations

from ..models import ScoreResult


def recommendation_summary(score: ScoreResult) -> str:
    if score.blockers:
        return "Disqualified or no-bid until blockers are resolved: " + "; ".join(score.blockers[:3])
    if score.recommendation == "PURSUE":
        return "Strong candidate for immediate CTG review and pursuit planning."
    if score.recommendation == "REVIEW":
        return "Worth human review before committing proposal effort."
    if score.recommendation == "TEAM":
        return "Best handled through a teaming or subcontracting path."
    if score.recommendation == "WATCH":
        return "Track for changes, partner fit, or a future better-timed opportunity."
    return "Low fit for current CTG pursuit."
