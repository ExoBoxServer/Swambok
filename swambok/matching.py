from __future__ import annotations

from .evaluation import DecisionEngine, merge_profiles
from .models import CollaboratorMatch, Evaluation, NormalizedOpportunity, ProfileSnapshot


class CollaboratorMatcher:
    def __init__(self, engine: DecisionEngine):
        self.engine = engine

    def match(
        self,
        opportunity: NormalizedOpportunity,
        primary: ProfileSnapshot,
        evaluation: Evaluation,
        candidates: list[ProfileSnapshot],
    ) -> list[CollaboratorMatch]:
        missing = [gap.capability for gap in evaluation.capability_gaps if gap.status == "missing"]
        results: list[CollaboratorMatch] = []
        for candidate in candidates:
            if candidate.id == primary.id:
                continue
            candidate_tags = [*candidate.capabilities, *candidate.technologies, *candidate.certifications]
            adds = [gap for gap in missing if any(gap.lower() in tag.lower() or tag.lower() in gap.lower() for tag in candidate_tags)]
            combined = merge_profiles(primary, [candidate])
            combined_evaluation = self.engine.evaluate(opportunity, combined)
            remaining = [gap.capability for gap in combined_evaluation.capability_gaps if gap.status == "missing"]
            shared = sorted(set(primary.capabilities) & set(candidate.capabilities))
            concerns: list[str] = []
            if candidate.availability and candidate.availability.lower() not in {"available", "immediate", "open"}:
                concerns.append(f"Availability is {candidate.availability}.")
            if candidate.location and primary.service_area and not any(area.lower() in candidate.location.lower() for area in primary.service_area):
                concerns.append("Location requires coordination; confirm remote delivery expectations.")
            score = min(100, 35 + 18 * len(adds) + max(0, combined_evaluation.fit_score - evaluation.fit_score))
            confidence = min(95, 45 + 10 * len(adds) + (10 if candidate.verification_state in {"demo-confirmed", "externally-verified"} else 0))
            results.append(CollaboratorMatch(
                profile_id=candidate.id,
                display_name=candidate.display_name,
                profile_type=candidate.profile_type,
                compatibility_score=score,
                confidence_score=confidence,
                capabilities_added=adds,
                remaining_gaps=remaining,
                shared_strengths=shared,
                conflicts=[],
                concerns=concerns,
                explanation=(f"Adds {', '.join(adds)} and raises combined fit to {combined_evaluation.fit_score}." if adds else "Provides adjacent capacity, but does not directly close the highest-priority gap."),
                fit_delta=combined_evaluation.fit_score - evaluation.fit_score,
                readiness_delta=combined_evaluation.readiness_score - evaluation.readiness_score,
                certifications_added=sorted(set(candidate.certifications) - set(primary.certifications)),
                experience_added=sorted(set(candidate.government_experience) - set(primary.government_experience)),
            ))
        return sorted(results, key=lambda item: (item.compatibility_score, item.confidence_score), reverse=True)
