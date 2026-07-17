from __future__ import annotations

import hashlib
import json
import re
from datetime import date, datetime
from typing import Iterable

from .db import new_id
from .models import CapabilityGap, Evaluation, Evidence, NormalizedOpportunity, ProfileSnapshot, Recommendation


EVALUATION_VERSION = "swambok-rules-1.0"


def _norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _contains(haystack: Iterable[str], needle: str) -> bool:
    target = _norm(needle)
    return any(target == _norm(item) or target in _norm(item) or _norm(item) in target for item in haystack if item)


def _expired(value: str) -> bool:
    if not value:
        return False
    for candidate in (value[:10], value.replace("Z", "+00:00")):
        try:
            return datetime.fromisoformat(candidate).date() < date.today()
        except ValueError:
            continue
    return False


def merge_profiles(primary: ProfileSnapshot, collaborators: list[ProfileSnapshot]) -> ProfileSnapshot:
    data = primary.model_dump()
    for field in (
        "naics", "psc", "certifications", "capabilities", "technologies", "industries",
        "government_experience", "commercial_experience", "preferred_agencies", "service_area",
    ):
        values: list[str] = []
        for profile in [primary, *collaborators]:
            values.extend(getattr(profile, field))
        data[field] = list(dict.fromkeys(values))
    data["id"] = primary.id
    data["display_name"] = primary.display_name + " pursuit team"
    data["remote_delivery"] = any(profile.remote_delivery for profile in [primary, *collaborators])
    clearances = [profile.clearance for profile in [primary, *collaborators] if profile.clearance]
    data["clearance"] = max(clearances, key=len) if clearances else ""
    return ProfileSnapshot.model_validate(data)


class DecisionEngine:
    def evaluate(self, opportunity: NormalizedOpportunity, profile: ProfileSnapshot) -> Evaluation:
        blockers: list[str] = []
        positives: list[str] = []
        risks: list[str] = []
        unknowns: list[str] = []
        evidence: list[Evidence] = []

        if opportunity.status.lower() not in {"active", "posted", "forecasted"}:
            blockers.append("The source marks this opportunity inactive or closed.")
        if _expired(opportunity.close_date):
            blockers.append("The response deadline has passed.")
        if opportunity.required_clearance and not _contains([profile.clearance], opportunity.required_clearance):
            blockers.append(f"Required clearance is not present: {opportunity.required_clearance}.")
        for certification in opportunity.mandatory_certifications:
            if not _contains(profile.certifications, certification):
                blockers.append(f"Mandatory certification is not present: {certification}.")
        if opportunity.set_aside:
            set_aside = _norm(opportunity.set_aside)
            if "small business" in set_aside and profile.sam_registered is False:
                blockers.append("The opportunity requires small-business eligibility, but SAM registration is not confirmed.")
            restricted = ["8 a", "hubzone", "sdvosb", "wosb"]
            for label in restricted:
                if label in set_aside and not _contains(profile.certifications, label):
                    blockers.append(f"The profile does not show the required set-aside certification: {opportunity.set_aside}.")
        if opportunity.kind.value == "grant" and opportunity.eligibility:
            eligible_text = " ".join(opportunity.eligibility).lower()
            if "small business" not in eligible_text and "for profit" not in eligible_text and "unrestricted" not in eligible_text:
                blockers.append("The published applicant types do not include this for-profit small business.")

        requirements = [(item, "explicit") for item in opportunity.explicit_requirements]
        requirements += [(item, "inferred") for item in opportunity.inferred_requirements]
        capabilities = [*profile.capabilities, *profile.technologies, *profile.certifications]
        gaps: list[CapabilityGap] = []
        for requirement, source in requirements:
            matched = _contains(capabilities, requirement)
            status = "satisfied" if matched else "missing"
            gaps.append(CapabilityGap(capability=requirement, status=status, mandatory=source == "explicit", source=source, evidence=f"Compared requirement '{requirement}' with confirmed profile capability tags."))
            if matched:
                positives.append(f"Capability aligned: {requirement}.")
                evidence.append(Evidence(finding=f"Capability match: {requirement}", profile_fact=requirement, opportunity_fact=requirement, source_field=f"{source}_requirements", rule_id="CAP-001"))

        if not opportunity.explicit_requirements:
            unknowns.append("The notice does not provide a complete explicit capability list.")
        if not opportunity.close_date:
            unknowns.append("Response or closing deadline is not available.")
        if not opportunity.description:
            unknowns.append("A detailed opportunity description is not available.")
        if opportunity.remote_allowed is None and not opportunity.location:
            unknowns.append("Delivery location and remote-work terms are unclear.")
        if opportunity.kind.value == "contract" and not opportunity.set_aside:
            unknowns.append("Set-aside status is not stated.")
        if opportunity.kind.value == "grant" and opportunity.cost_sharing is None:
            unknowns.append("Cost-sharing requirement is not stated.")

        score = 18
        if set(opportunity.naics) & set(profile.naics):
            score += 18
            positives.append("NAICS alignment is present.")
            evidence.append(Evidence(finding="NAICS alignment", profile_fact=", ".join(profile.naics), opportunity_fact=", ".join(opportunity.naics), source_field="naics", rule_id="FIT-NAICS"))
        if set(opportunity.psc) & set(profile.psc):
            score += 8
            positives.append("PSC alignment is present.")
        satisfied = sum(gap.status == "satisfied" for gap in gaps)
        if gaps:
            score += round(38 * satisfied / len(gaps))
        elif opportunity.description:
            score += 8
        tech_hits = sum(_contains(profile.technologies, tech) for tech in opportunity.technologies)
        if opportunity.technologies:
            score += round(10 * tech_hits / len(opportunity.technologies))
        if _contains(profile.preferred_agencies, opportunity.agency):
            score += 5
            positives.append("The agency is on the profile's preferred list.")
        if profile.remote_delivery and opportunity.remote_allowed:
            score += 5
            positives.append("Remote-delivery preferences align.")
        if opportunity.location and profile.service_area and _contains(profile.service_area, opportunity.location):
            score += 5
            positives.append("Geographic service area aligns.")
        if opportunity.award_ceiling and profile.preferred_contract_max and opportunity.award_ceiling > profile.preferred_contract_max * 2:
            risks.append("The likely scope is materially larger than the profile's preferred project range.")
            score -= 8
        if opportunity.close_date and not _expired(opportunity.close_date):
            try:
                days = (datetime.fromisoformat(opportunity.close_date[:10]).date() - date.today()).days
                if days <= 10:
                    risks.append(f"Compressed response window: {days} days remain.")
                    score -= 6
            except ValueError:
                unknowns.append("The closing date format could not be verified.")

        missing = [gap for gap in gaps if gap.status == "missing"]
        if missing:
            risks.append(f"{len(missing)} capability requirement(s) are not satisfied by the current profile.")
        score = max(0, min(100, score))
        if blockers:
            score = min(score, 15)
            recommendation = Recommendation.PASS
            next_action = "Confirm the blocking eligibility facts against the official notice before taking further action."
        elif missing and score >= 48:
            recommendation = Recommendation.TEAM
            next_action = "Find a collaborator who closes the documented capability gaps, then re-evaluate the combined team."
        elif len(unknowns) >= 2 or confidence_from_unknowns(unknowns) < 45:
            recommendation = Recommendation.REVIEW
            next_action = "Resolve the listed unknowns and confirm source requirements before committing."
        elif score >= 70:
            recommendation = Recommendation.PURSUE
            next_action = "Open a pursuit workspace and begin a human go/no-go review."
        elif unknowns or score >= 42:
            recommendation = Recommendation.REVIEW
            next_action = "Resolve the listed unknowns and confirm source requirements before committing."
        else:
            recommendation = Recommendation.PASS
            next_action = "Pass for now; preserve the decision as a preference signal that can be reset."

        known_checks = 7
        known = sum(bool(value) for value in [opportunity.description, opportunity.close_date, opportunity.agency, requirements, opportunity.location or opportunity.remote_allowed is not None, opportunity.set_aside or opportunity.eligibility, opportunity.award_ceiling or opportunity.estimated_funding])
        confidence = max(20, min(95, 35 + round(60 * known / known_checks) - 5 * len(unknowns)))
        payload = {"opportunity": opportunity.model_dump(mode="json"), "profile": profile.model_dump(mode="json"), "version": EVALUATION_VERSION}
        input_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        return Evaluation(
            id=new_id("eval"), opportunity_id=opportunity.id, profile_id=profile.id,
            recommendation=recommendation, fit_score=score, confidence_score=confidence,
            hard_blockers=list(dict.fromkeys(blockers)), positive_factors=list(dict.fromkeys(positives)),
            risks=list(dict.fromkeys(risks)), unknowns=list(dict.fromkeys(unknowns)), capability_gaps=gaps,
            evidence=evidence, recommended_next_action=next_action, evaluation_version=EVALUATION_VERSION,
            model_version="deterministic-rules", generated_by="deterministic", input_hash=input_hash,
        )


def confidence_from_unknowns(unknowns: list[str]) -> int:
    return max(20, 80 - 18 * len(unknowns))
