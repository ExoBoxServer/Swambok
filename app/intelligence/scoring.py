from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Tuple

from ..config import Settings
from ..models import NormalizedOpportunity, ScoreResult
from .profiles import ProfileStore


ALIGNMENT_MODEL_VERSION = "1.1"
ACTIONABLE_RECOMMENDATIONS = {"PURSUE", "REVIEW", "PARTNER", "TEAM"}


def _normalize_text(value: str) -> str:
    value = re.sub(r"[\s\-/]+", " ", (value or "").lower())
    return re.sub(r"\s+", " ", value).strip()


def _flatten(value: Any) -> Iterable[str]:
    if value is None:
        return []
    if isinstance(value, dict):
        items: List[str] = []
        for key, item in value.items():
            items.append(str(key))
            items.extend(_flatten(item))
        return items
    if isinstance(value, (list, tuple, set)):
        items = []
        for item in value:
            items.extend(_flatten(item))
        return items
    return [str(value)]


def _combined_text(opp: NormalizedOpportunity) -> str:
    fields: List[str] = [
        opp.notice_id,
        opp.solicitation_number,
        opp.title,
        opp.description,
        opp.notice_type,
        opp.set_aside_code,
        opp.set_aside_description,
        opp.agency,
        opp.sub_agency,
        opp.office,
        opp.naics,
        opp.psc,
    ]
    fields.extend(_flatten(opp.place_of_performance))
    fields.extend(_flatten(opp.resource_links))
    fields.extend(_flatten(opp.attachment_metadata))
    fields.extend(_flatten(opp.source_snapshot))
    return _normalize_text(" ".join(fields))


def _contains_phrase(text: str, phrase: str) -> bool:
    phrase = _normalize_text(phrase)
    if not phrase:
        return False
    pattern = re.escape(phrase).replace(r"\ ", r"\s+")
    return re.search(rf"(?<![a-z0-9]){pattern}(?![a-z0-9])", text) is not None


def _matches(text: str, terms: Iterable[str], limit: Optional[int] = None) -> List[str]:
    hits = []
    seen = set()
    for term in sorted((str(term) for term in terms), key=len, reverse=True):
        key = _normalize_text(term)
        if key in seen:
            continue
        if _contains_phrase(text, key):
            hits.append(term)
            seen.add(key)
            if limit and len(hits) >= limit:
                break
    return hits


def _days_until(date_text: str) -> int | None:
    if not date_text:
        return None
    candidates = [date_text.replace("Z", "+00:00"), date_text[:10]]
    for candidate in candidates:
        try:
            dt = datetime.fromisoformat(candidate)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return (dt - datetime.now(timezone.utc)).days
        except ValueError:
            continue
    return None


def _bounded(value: float) -> int:
    return max(0, min(100, int(round(value))))


def _dedupe(items: Iterable[str]) -> List[str]:
    output: List[str] = []
    seen = set()
    for item in items:
        normalized = _normalize_text(item)
        if normalized and normalized not in seen:
            output.append(item)
            seen.add(normalized)
    return output


class OpportunityScorer:
    def __init__(self, profiles: ProfileStore, settings: Settings | None = None):
        self.profiles = profiles
        self.settings = settings
        self.policy = profiles.scoring_policy
        self.model = profiles.alignment_model
        self.model_version = str(self.model.get("model_version", ALIGNMENT_MODEL_VERSION))

    def score(self, opp: NormalizedOpportunity) -> ScoreResult:
        text = _combined_text(opp)
        profile = self.profiles.profile_for_naics(opp.naics)
        lane = self.profiles.lane(profile.get("capability_lane", ""))
        role = str(self.model.get("naics_roles", {}).get(str(opp.naics), "unprofiled"))
        eligibility = self._eligibility()
        rule_hash = self._rule_hash(eligibility)

        strong_hits = _matches(text, self.model.get("prime_ready_terms", []), limit=12)
        moderate_hits = _matches(text, self.model.get("moderate_terms", []), limit=12)
        partner_hits = _matches(text, self.model.get("partner_dependent_terms", []), limit=10)
        non_core_hits = _matches(text, self.model.get("non_core_terms", []), limit=10)
        generic_hits = _matches(text, self.model.get("generic_terms_requiring_context", []), limit=8)
        tech_context_hits = _matches(text, self.model.get("technology_context_terms", []), limit=8)
        hard_term_hits = _matches(text, self.model.get("hard_blocker_terms", []), limit=8)
        policy_blockers = self._policy_blocker_hits(text)

        set_aside = self._set_aside_status(opp, eligibility)
        days_left = _days_until(opp.response_deadline)

        reasons: List[str] = []
        risks: List[str] = []
        blockers: List[str] = []

        if profile:
            reasons.append(f"NAICS {opp.naics} is tracked as {profile.get('title')} ({role.replace('_', ' ')}).")
        else:
            risks.append(f"NAICS {opp.naics or 'unknown'} is not in the CTG profile list.")

        matched_capabilities = _dedupe(strong_hits + moderate_hits + partner_hits)
        capability_aligned = self._capability_gate(strong_hits, moderate_hits, partner_hits, tech_context_hits, role)
        partner_dependent = bool(partner_hits) or role == "partner_dependent"

        if matched_capabilities:
            reasons.append("CTG capability alignment: " + ", ".join(matched_capabilities[:6]) + ".")
        if not capability_aligned:
            risks.append("No CTG capability gate passed; score is capped at 39.")
        if generic_hits and not matched_capabilities:
            risks.append("Only generic terms were present without CTG technology context: " + ", ".join(generic_hits[:5]) + ".")
        if non_core_hits:
            risks.append("Non-core scope signals: " + ", ".join(non_core_hits[:6]) + ".")

        blockers.extend(policy_blockers)
        for hit in hard_term_hits:
            label = f"Hard blocker term detected: {hit}."
            if label not in blockers:
                blockers.append(label)

        notice = (opp.notice_type or "").lower()
        if any(token in notice for token in ("award", "justification", "j&a")):
            blockers.append("Notice appears to be an award/justification rather than an open pursuit.")
        if opp.active_state != "active":
            blockers.append("Notice is not active.")

        if days_left is None:
            risks.append("Response deadline was not available or could not be parsed.")
        elif days_left < 0:
            blockers.append("Response deadline has passed.")
        elif days_left <= 5:
            risks.append(f"Response period is urgent: {days_left} days remain.")
        elif days_left <= 14:
            reasons.append(f"Response window is workable but near-term: {days_left} days remain.")

        if set_aside["blocker"]:
            blockers.append(set_aside["blocker"])
        elif set_aside["eligible"]:
            reasons.append(set_aside["message"])
        else:
            risks.append(set_aside["message"])

        components = self._component_scores(
            opp=opp,
            profile=profile,
            role=role,
            capability_aligned=capability_aligned,
            partner_dependent=partner_dependent,
            strong_hits=strong_hits,
            moderate_hits=moderate_hits,
            partner_hits=partner_hits,
            non_core_hits=non_core_hits,
            blockers=blockers,
            days_left=days_left,
            set_aside=set_aside,
        )
        overall = self._weighted_score(components)

        if not capability_aligned:
            overall = min(overall, 39)
            components["capability_fit"] = min(components["capability_fit"], 39)
        if non_core_hits and not strong_hits:
            overall = min(overall, 39)
        if blockers:
            overall = min(overall, 29)

        components["overall_score"] = overall
        recommendation = self._recommendation(overall, blockers, capability_aligned, non_core_hits, partner_dependent)
        pursuit_model = self._pursuit_model(recommendation, profile, partner_dependent, blockers)
        sizing = self._sizing(text, components, blockers)
        evaluation_timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

        return ScoreResult(
            overall_score=overall,
            recommendation=recommendation,
            pursuit_model=pursuit_model,
            component_scores=components,
            reasons=reasons,
            blockers=blockers,
            risks=risks,
            likely_value_band=sizing["likely_value_band"],
            bid_effort=sizing["bid_effort"],
            delivery_complexity=sizing["delivery_complexity"],
            working_capital_pressure=sizing["working_capital_pressure"],
            alignment_model_version=self.model_version,
            evaluation_timestamp=evaluation_timestamp,
            rule_hash=rule_hash,
            matched_capabilities=matched_capabilities,
            eligibility_status=set_aside["status"],
            next_action=self._next_action(recommendation, days_left),
        )

    def _eligibility(self) -> Dict[str, bool]:
        defaults = self.model.get("default_eligibility", {})
        if self.settings is None:
            return {key: bool(value) for key, value in defaults.items()}
        return {
            "CTG_SMALL_BUSINESS": bool(self.settings.ctg_small_business),
            "CTG_WOSB": bool(self.settings.ctg_wosb),
            "CTG_EDWOSB": bool(self.settings.ctg_edwosb),
            "CTG_SDVOSB": bool(self.settings.ctg_sdvosb),
            "CTG_VOSB": bool(self.settings.ctg_vosb),
            "CTG_HUBZONE": bool(self.settings.ctg_hubzone),
            "CTG_8A": bool(self.settings.ctg_8a),
        }

    def _rule_hash(self, eligibility: Dict[str, bool]) -> str:
        payload = {"alignment_model": self.model, "eligibility": eligibility}
        return hashlib.sha256(json.dumps(payload, ensure_ascii=True, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    def _policy_blocker_hits(self, text: str) -> List[str]:
        hits = []
        for blocker in self.policy.get("hard_blockers", []):
            if any(_contains_phrase(text, term) for term in blocker.get("terms", [])):
                hits.append(str(blocker.get("label", "Policy hard blocker detected.")))
        return hits

    def _capability_gate(
        self,
        strong_hits: List[str],
        moderate_hits: List[str],
        partner_hits: List[str],
        tech_context_hits: List[str],
        role: str,
    ) -> bool:
        if strong_hits:
            return True
        if tech_context_hits and len(moderate_hits) >= 1 and role in {"core", "adjacent", "partner_dependent"}:
            return True
        if tech_context_hits and partner_hits:
            return True
        return False

    def _set_aside_status(self, opp: NormalizedOpportunity, eligibility: Dict[str, bool]) -> Dict[str, Any]:
        raw = _normalize_text(f"{opp.set_aside_code} {opp.set_aside_description}").upper()
        if not raw or "UNRESTRICTED" in raw or "FULL AND OPEN" in raw or "NOT SET ASIDE" in raw:
            return {
                "status": "open_competition",
                "eligible": False,
                "blocker": "",
                "message": "No restrictive set-aside shown; competition risk may be higher.",
            }

        checks: List[Tuple[str, str, bool, str]] = [
            ("CTG_EDWOSB", "EDWOSB", bool(re.search(r"\bEDWOSB\b|ECONOMICALLY DISADVANTAGED WOMEN", raw)), "EDWOSB set-aside requires eligibility CTG does not currently claim."),
            ("CTG_WOSB", "WOSB", bool(re.search(r"\bWOSB\b|WOMEN OWNED|WOMEN-OWNED", raw)), "WOSB set-aside requires eligibility CTG does not currently claim."),
            ("CTG_SDVOSB", "SDVOSB", bool(re.search(r"\bSDVOSB\b|SERVICE DISABLED|SERVICE-DISABLED", raw)), "SDVOSB set-aside requires eligibility CTG does not currently claim."),
            ("CTG_VOSB", "VOSB", bool(re.search(r"\bVOSB\b|VETERAN OWNED|VETERAN-OWNED", raw)) and "SDVOSB" not in raw, "VOSB set-aside requires eligibility CTG does not currently claim."),
            ("CTG_HUBZONE", "HUBZone", bool(re.search(r"\bHZC\b|HUBZONE|HUB ZONE", raw)), "HUBZone set-aside requires eligibility CTG does not currently claim."),
            ("CTG_8A", "8(a)", bool(re.search(r"\b8A\b|\b8AN\b|8\s*\(\s*A\s*\)|8 A", raw)), "8(a) set-aside requires eligibility CTG does not currently claim."),
            ("CTG_SMALL_BUSINESS", "Small Business", bool(re.search(r"\bSBA\b|\bSBP\b|SMALL BUSINESS|TOTAL SMALL", raw)), "Small Business set-aside matches CTG eligibility."),
        ]
        for key, label, matched, message in checks:
            if not matched:
                continue
            if eligibility.get(key, False):
                return {
                    "status": f"eligible_{label.lower().replace(' ', '_').replace('(', '').replace(')', '')}",
                    "eligible": True,
                    "blocker": "",
                    "message": message,
                }
            return {
                "status": f"ineligible_{label.lower().replace(' ', '_').replace('(', '').replace(')', '')}",
                "eligible": False,
                "blocker": message,
                "message": message,
            }

        return {
            "status": "set_aside_review_required",
            "eligible": False,
            "blocker": "",
            "message": f"Set-aside requires review: {opp.set_aside_description or opp.set_aside_code}.",
        }

    def _component_scores(
        self,
        *,
        opp: NormalizedOpportunity,
        profile: Dict[str, Any],
        role: str,
        capability_aligned: bool,
        partner_dependent: bool,
        strong_hits: List[str],
        moderate_hits: List[str],
        partner_hits: List[str],
        non_core_hits: List[str],
        blockers: List[str],
        days_left: int | None,
        set_aside: Dict[str, Any],
    ) -> Dict[str, int]:
        priority = int(profile.get("priority", 1) or 1)
        role_base = {
            "core": 84,
            "adjacent": 68,
            "partner_dependent": 60,
            "market_intelligence": 44,
            "unprofiled": 32,
        }.get(role, 40)
        capability = 30
        if strong_hits:
            capability = 72 + min(22, len(strong_hits) * 6) + min(6, len(moderate_hits) * 2)
        elif moderate_hits:
            capability = 56 + min(18, len(moderate_hits) * 5)
        elif partner_hits:
            capability = 52 + min(16, len(partner_hits) * 4)
        if not capability_aligned:
            capability = min(capability, 39)
        if non_core_hits:
            capability -= 18 if not strong_hits else 8

        naics = role_base + min(8, priority * 2)
        location_sensitivity = str(profile.get("location_sensitivity", "medium"))
        pop_state = (opp.place_of_performance or {}).get("state", "")
        lane_id = str(profile.get("capability_lane", ""))
        remote_friendly = lane_id in {"software", "hosting", "automation_ai"} or not pop_state
        delivery = 70
        if remote_friendly:
            delivery = 82
        elif pop_state in {"MN", ""}:
            delivery = 76
        elif location_sensitivity == "high":
            delivery = 52
        if partner_dependent:
            delivery -= 8
        if non_core_hits:
            delivery -= 18

        procurement = 55
        if set_aside["eligible"]:
            procurement = 78
        elif set_aside["status"] == "open_competition":
            procurement = 52
        elif set_aside["status"].startswith("ineligible"):
            procurement = 5
        elif set_aside["status"] == "set_aside_review_required":
            procurement = 42

        timing = 45
        if days_left is None:
            timing = 42
        elif days_left < 0:
            timing = 5
        elif days_left <= 5:
            timing = 30
        elif days_left <= 14:
            timing = 66
        else:
            timing = 84

        business = 70 + min(12, priority * 2)
        if partner_dependent:
            business -= 10
        if set_aside["status"].startswith("ineligible"):
            business = 10
        if non_core_hits:
            business -= 25
        if blockers:
            business = min(business, 18)

        strategic = 58 + min(18, priority * 3)
        if role == "core":
            strategic += 12
        elif role == "market_intelligence":
            strategic -= 18
        if strong_hits:
            strategic += 8
        if non_core_hits:
            strategic -= 22

        risk = 82
        if not capability_aligned:
            risk -= 25
        if partner_dependent:
            risk -= 8
        if non_core_hits:
            risk -= 25
        if days_left is None or (days_left is not None and days_left <= 5):
            risk -= 12
        if set_aside["status"].startswith("ineligible"):
            risk -= 60
        if blockers:
            risk = min(risk, 15)

        return {
            "capability_fit": _bounded(capability),
            "naics_fit": _bounded(naics),
            "delivery_fit": _bounded(delivery),
            "business_feasibility": _bounded(business),
            "procurement_access": _bounded(procurement),
            "timing": _bounded(timing),
            "strategic_value": _bounded(strategic),
            "risk": _bounded(risk),
        }

    def _weighted_score(self, components: Dict[str, int]) -> int:
        weights = self.model.get("domain_weights", {})
        weighted = 0.0
        total = 0.0
        for key, weight in weights.items():
            if key == "overall_score":
                continue
            weighted += float(weight) * components.get(key, 0)
            total += float(weight)
        return _bounded(weighted / total if total else 0)

    def _recommendation(
        self,
        overall: int,
        blockers: List[str],
        capability_aligned: bool,
        non_core_hits: List[str],
        partner_dependent: bool,
    ) -> str:
        if blockers:
            return "DISQUALIFIED"
        if not capability_aligned:
            return "NON-CORE" if non_core_hits else "IGNORE"
        if partner_dependent and overall >= 50:
            return "PARTNER"
        if overall >= 80:
            return "PURSUE"
        if overall >= 58:
            return "REVIEW"
        if overall >= 45:
            return "WATCH"
        return "IGNORE"

    def _pursuit_model(
        self,
        recommendation: str,
        profile: Dict[str, Any],
        partner_dependent: bool,
        blockers: List[str],
    ) -> str:
        if blockers or recommendation in {"DISQUALIFIED", "NON-CORE", "IGNORE"}:
            return "Not Suitable"
        if recommendation == "PARTNER" or partner_dependent:
            return "Partner / Supplier Path"
        if recommendation == "TEAM":
            return "Teaming Candidate"
        if profile.get("default_pursuit_model"):
            return str(profile["default_pursuit_model"])
        if recommendation == "PURSUE":
            return "Prime Candidate"
        return "Manual Review"

    def _next_action(self, recommendation: str, days_left: int | None) -> str:
        deadline_note = ""
        if days_left is not None and days_left <= 7:
            deadline_note = " Treat as time-sensitive."
        actions = {
            "PURSUE": "Run bid/no-bid review and inspect solicitation package.",
            "REVIEW": "Manually verify scope, buyer fit, and response requirements.",
            "PARTNER": "Assess supplier or teaming path before committing CTG as prime.",
            "TEAM": "Identify partner coverage for required capability gaps.",
            "WATCH": "Track for amendment or clarified scope.",
            "NON-CORE": "Suppress from action list; retain as market signal only.",
            "IGNORE": "No CTG action recommended.",
            "DISQUALIFIED": "Do not pursue unless eligibility or blocker status changes.",
        }
        return actions.get(recommendation, "Manual review required.") + deadline_note

    def _sizing(self, text: str, components: Dict[str, int], blockers: List[str]) -> Dict[str, str]:
        large_terms = ("enterprise", "national", "multi year", "multi year", "idiq", "idq", "bpa", "blanket purchase")
        small_terms = ("micro purchase", "single workstation", "one time", "one time purchase")
        if any(term in text for term in large_terms):
            value = "Large"
            effort = "Very High"
            complexity = "High"
            capital = "High"
        elif any(term in text for term in small_terms):
            value = "Micro"
            effort = "Low"
            complexity = "Low"
            capital = "Low"
        elif components.get("capability_fit", 0) >= 75 and components.get("delivery_fit", 0) >= 65:
            value = "Small / Mid"
            effort = "Moderate"
            complexity = "Moderate"
            capital = "Moderate"
        else:
            value = "Unknown"
            effort = "Moderate"
            complexity = "Unknown"
            capital = "Unknown"
        if blockers:
            effort = "High"
            complexity = "Specialized"
            capital = "Unknown"
        return {
            "likely_value_band": value,
            "bid_effort": effort,
            "delivery_complexity": complexity,
            "working_capital_pressure": capital,
        }
