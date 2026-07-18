from __future__ import annotations

import hashlib
from itertools import combinations

from .evaluation import DecisionEngine, merge_profiles
from .models import Evaluation, NormalizedOpportunity, ProfileSnapshot, TeamProposal
from .ontology import normalize_capability_text


def _role(profile: ProfileSnapshot) -> str:
    searchable = " ".join([*profile.capabilities, *profile.certifications]).lower()
    if "security" in searchable or "fedramp" in searchable or "zero trust" in searchable:
        return "Security lead"
    if profile.profile_type == "professional":
        return "Technical specialist"
    if "project management" in searchable:
        return "Project lead"
    return "Specialist subcontractor"


class TeamAssemblyEngine:
    """Bounded deterministic team search with visible optimization objectives."""

    OBJECTIVES = {"fewest": "Fewest collaborators", "readiness": "Highest readiness", "technical": "Best technical coverage", "local": "Best local team"}

    def __init__(self, decision_engine: DecisionEngine):
        self.decision_engine = decision_engine

    def propose(
        self,
        opportunity: NormalizedOpportunity,
        primary: ProfileSnapshot,
        evaluation: Evaluation,
        candidates: list[ProfileSnapshot],
        *,
        objective: str = "fewest",
        limit: int = 4,
    ) -> list[TeamProposal]:
        objective = objective if objective in self.OBJECTIVES else "fewest"
        missing = [gap.capability for gap in evaluation.capability_gaps if gap.status == "missing"]
        useful = []
        for candidate in candidates:
            tags = [*candidate.capabilities, *candidate.technologies, *candidate.certifications]
            closes = [gap for gap in missing if self.decision_engine.capability_match(tags, gap)]
            if closes:
                useful.append((candidate, closes))
        useful = useful[:8]
        proposals: list[TeamProposal] = []
        max_size = min(3, len(useful))
        for size in range(1, max_size + 1):
            for group in combinations(useful, size):
                members = [entry[0] for entry in group]
                combined_profile = merge_profiles(primary, members)
                combined = self.decision_engine.evaluate(opportunity, combined_profile)
                remaining = [gap.capability for gap in combined.capability_gaps if gap.status == "missing"]
                closed = [gap for gap in missing if normalize_capability_text(gap) not in {normalize_capability_text(value) for value in remaining}]
                capabilities_added = sorted(set(value for member in members for value in member.capabilities) - set(primary.capabilities))
                certifications_added = sorted(set(value for member in members for value in member.certifications) - set(primary.certifications))
                conflicts = [f"{member.display_name}: availability is {member.availability}." for member in members if member.availability and member.availability.lower() not in {"available", "immediate", "open"}]
                locations = {member.location for member in members if member.location}
                new_risks = list(conflicts)
                if len(locations) > 2 and not all(member.remote_delivery for member in members):
                    new_risks.append("Distributed delivery requires location and availability coordination.")
                identity = "|".join(sorted(member.id for member in members))
                proposal_id = "proposal_" + hashlib.sha256(f"{opportunity.id}|{objective}|{identity}".encode()).hexdigest()[:12]
                proposals.append(TeamProposal(
                    id=proposal_id, objective=self.OBJECTIVES[objective], member_profile_ids=[member.id for member in members],
                    member_names=[member.display_name for member in members], proposed_roles={member.id: _role(member) for member in members},
                    capabilities_added=capabilities_added, certifications_added=certifications_added,
                    gaps_closed=closed, gaps_remaining=remaining, conflicts=conflicts, new_risks=new_risks,
                    combined_fit=combined.fit_score, combined_confidence=combined.confidence_score,
                    combined_readiness=combined.readiness_score,
                    explanation=f"{len(members)} collaborator(s) close {len(closed)} of {len(missing)} current gaps; {len(remaining)} remain unresolved.",
                ))

        def rank(item: TeamProposal):
            if objective == "fewest":
                return (-len(item.member_profile_ids), -len(item.gaps_remaining), item.combined_readiness, item.combined_fit)
            if objective == "readiness":
                return (item.combined_readiness, -len(item.gaps_remaining), item.combined_fit, -len(item.member_profile_ids))
            if objective == "local":
                local_count = sum(primary.location.split(",")[-1].strip() in candidate.location for candidate in candidates if candidate.id in item.member_profile_ids)
                return (local_count, -len(item.gaps_remaining), item.combined_readiness, item.combined_fit)
            return (len(item.gaps_closed), -len(item.gaps_remaining), item.combined_fit, item.combined_readiness)

        return sorted(proposals, key=rank, reverse=True)[:limit]
