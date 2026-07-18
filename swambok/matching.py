from __future__ import annotations

import hashlib
import json

from .evaluation import DecisionEngine, merge_profiles
from .models import CollaboratorMatch, Evaluation, Evidence, NormalizedOpportunity, ProfileSnapshot


MATCHING_RULE_VERSION = "matching-rules-3.0"
ONTOLOGY_VERSION = "capability-ontology-1.0"


def recommended_role(profile: ProfileSnapshot, capabilities: list[str]) -> str:
    text = " ".join([*capabilities, *profile.certifications, *profile.collaboration_preferences]).lower()
    if "security" in text or "zero trust" in text or "fedramp" in text:
        return "Security lead"
    if profile.profile_type == "professional":
        return "Technical specialist"
    if "university" in text or "research" in text:
        return "Research partner"
    if "nonprofit" in text or "community" in text:
        return "Program delivery partner"
    return "Specialist subcontractor"


class CollaboratorMatcher:
    """Deterministic opportunity-specific matching with incremental-value checks."""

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
            candidate_tags = [*candidate.capabilities, *candidate.technologies, *candidate.certifications, *candidate.cloud_platforms]
            adds = [gap for gap in missing if self.engine.capability_match(candidate_tags, gap)]
            combined = merge_profiles(primary, [candidate])
            combined_evaluation = self.engine.evaluate(opportunity, combined)
            remaining = [gap.capability for gap in combined_evaluation.capability_gaps if gap.status == "missing"]
            shared = sorted(set(primary.capabilities) & set(candidate.capabilities))
            conflicts: list[str] = []
            timing: list[str] = []
            unknowns: list[str] = []
            evidence: list[Evidence] = []

            available = candidate.availability.strip().lower() in {"available", "immediate", "open", "available now"}
            if candidate.availability and not available:
                timing.append(f"Availability is {candidate.availability}.")
            elif not candidate.availability:
                unknowns.append("Candidate availability is not stated.")
            if candidate.location and primary.service_area and not any(area.lower() in candidate.location.lower() for area in primary.service_area):
                remote_alignment = bool(opportunity.remote_allowed and primary.remote_delivery and candidate.remote_delivery)
                if not candidate.remote_delivery:
                    conflicts.append("Candidate location is outside the service area and remote delivery is not confirmed.")
                elif not remote_alignment:
                    timing.append("Location differs; remote coordination must be confirmed.")
            if not adds:
                conflicts.append("No incremental capability closes a documented gap.")
            for capability in adds:
                evidence.append(Evidence(
                    finding=f"Incremental capability: {capability}", profile_fact=capability,
                    opportunity_fact=capability, source_field="candidate_profile.capabilities", rule_id="MATCH3-INCREMENTAL",
                ))

            preferred_roles = " ".join(candidate.collaboration_preferences + candidate.engagement_preferences).lower()
            strategic = 10
            if opportunity.family.value == "PROCUREMENT" and ("sub" in preferred_roles or "team" in preferred_roles):
                strategic += 12
            if opportunity.family.value == "GRANT" and any(value in preferred_roles for value in ("grant", "research", "program")):
                strategic += 12
            if opportunity.agency and any(opportunity.agency.lower() in agency.lower() or agency.lower() in opportunity.agency.lower() for agency in candidate.preferred_agencies):
                strategic += 8
            trust_bonus = {"externally-verified": 16, "demo-confirmed": 12, "user-confirmed": 9, "self-declared": 4}.get(candidate.verification_state, 0)
            incremental = min(48, 16 * len(adds))
            fit_delta = combined_evaluation.fit_score - evaluation.fit_score
            readiness_delta = combined_evaluation.readiness_score - evaluation.readiness_score
            fit = max(0, min(100, 14 + incremental + strategic + max(0, fit_delta)))
            confidence = max(20, min(95, 38 + 10 * len(adds) + trust_bonus - 8 * len(unknowns)))
            readiness = max(0, min(100, combined_evaluation.readiness_score - 18 * len(conflicts) - (12 if timing else 0)))
            eligibility = "ineligible" if conflicts and not adds else "conditional" if conflicts or timing else "eligible"

            if not adds or eligibility == "ineligible":
                recommendation = "NO_MATCH"
                action = "Do not request this match unless the documented gap or candidate evidence changes."
            elif timing or unknowns or confidence < 60:
                recommendation = "REVIEW"
                action = "Confirm availability, role, and supporting evidence before requesting a connection."
            elif not remaining and readiness >= 65:
                recommendation = "STRONG_MATCH"
                action = "Request an opportunity-specific connection for the recommended role."
            else:
                recommendation = "POSSIBLE_MATCH"
                action = "Review the remaining gaps and consider a multi-party team."

            canonical = {
                "opportunity": opportunity.id, "primary": primary.id, "candidate": candidate.id,
                "missing": missing, "adds": adds, "remaining": remaining,
                "rules": MATCHING_RULE_VERSION, "ontology": ONTOLOGY_VERSION,
                "evaluation": evaluation.input_hash,
            }
            input_hash = hashlib.sha256(json.dumps(canonical, sort_keys=True).encode()).hexdigest()
            explanation = (
                f"Adds {', '.join(adds)}; combined fit {combined_evaluation.fit_score}, readiness {combined_evaluation.readiness_score}."
                if adds else "Capability overlap is adjacent or redundant and does not close a documented gap."
            )
            results.append(CollaboratorMatch(
                profile_id=candidate.id, display_name=candidate.display_name, profile_type=candidate.profile_type,
                compatibility_score=fit, confidence_score=confidence, readiness_score=readiness,
                capabilities_added=adds, remaining_gaps=remaining, shared_strengths=shared,
                conflicts=conflicts, concerns=[*timing, *unknowns], timing_concerns=timing,
                explanation=explanation, fit_delta=fit_delta, readiness_delta=readiness_delta,
                certifications_added=sorted(set(candidate.certifications) - set(primary.certifications)),
                experience_added=sorted(set(candidate.government_experience) - set(primary.government_experience)),
                recommendation=recommendation, evidence=evidence, risks=conflicts, unknowns=unknowns,
                recommended_role=recommended_role(candidate, adds), recommended_next_action=action,
                eligibility_state=eligibility, matching_rule_version=MATCHING_RULE_VERSION,
                ontology_version=ONTOLOGY_VERSION, evaluation_version=evaluation.evaluation_version,
                source_data_version=opportunity.classification_version, input_hash=input_hash,
            ))
        priority = {"STRONG_MATCH": 3, "POSSIBLE_MATCH": 2, "REVIEW": 1, "NO_MATCH": 0}
        return sorted(results, key=lambda item: (priority[item.recommendation], item.compatibility_score, item.confidence_score), reverse=True)
