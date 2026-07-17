from __future__ import annotations

import json
import logging
from typing import Any, Dict

import requests

from ..config import Settings
from ..models import NormalizedOpportunity, ScoreResult
from .recommendation import recommendation_summary

log = logging.getLogger(__name__)


class AIReviewer:
    def __init__(self, settings: Settings):
        self.settings = settings

    def review(self, opp: NormalizedOpportunity, score: ScoreResult) -> Dict[str, Any]:
        if not self.settings.configured_for_ai:
            return self.deterministic_review(opp, score)
        try:
            return self._openai_compatible_review(opp, score)
        except Exception as exc:
            log.warning("AI review failed safely for notice %s: %s", opp.notice_id, exc)
            fallback = self.deterministic_review(opp, score)
            fallback["ai_error"] = "AI review failed; deterministic summary used."
            return fallback

    def deterministic_review(self, opp: NormalizedOpportunity, score: ScoreResult) -> Dict[str, Any]:
        return {
            "generated_by": "deterministic",
            "executive_summary": recommendation_summary(score),
            "likely_deliverables": self._deliverables(opp),
            "major_requirements": [],
            "major_advantages": score.reasons[:5],
            "major_risks": score.risks[:5] + score.blockers[:5],
            "missing_information": self._missing(opp),
            "relevant_ctg_projects": self._projects(opp),
            "prime_teaming_recommendation": score.pursuit_model,
            "pursuit_recommendation": score.recommendation,
            "clarification_questions": self._questions(opp, score),
        }

    def _openai_compatible_review(self, opp: NormalizedOpportunity, score: ScoreResult) -> Dict[str, Any]:
        endpoint = self.settings.ai_base_url.rstrip("/") + "/chat/completions"
        prompt = {
            "notice": {
                "title": opp.title,
                "description": opp.description[:12000],
                "agency": opp.agency,
                "notice_type": opp.notice_type,
                "naics": opp.naics,
                "response_deadline": opp.response_deadline,
                "set_aside": opp.set_aside_description or opp.set_aside_code,
            },
            "deterministic_score": {
                "overall_score": score.overall_score,
                "recommendation": score.recommendation,
                "pursuit_model": score.pursuit_model,
                "reasons": score.reasons,
                "risks": score.risks,
                "blockers": score.blockers,
            },
            "instruction": "Return strict JSON. Do not invent contract facts. Mark uncertain inferences explicitly.",
        }
        response = requests.post(
            endpoint,
            headers={
                "Authorization": f"Bearer {self.settings.ai_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.settings.ai_model,
                "messages": [
                    {"role": "system", "content": "You are a cautious government-contracting analyst for internal CTG review."},
                    {"role": "user", "content": json.dumps(prompt, ensure_ascii=True)},
                ],
                "temperature": 0.1,
                "response_format": {"type": "json_object"},
            },
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        required = {
            "executive_summary",
            "likely_deliverables",
            "major_requirements",
            "major_advantages",
            "major_risks",
            "missing_information",
            "relevant_ctg_projects",
            "prime_teaming_recommendation",
            "pursuit_recommendation",
            "clarification_questions",
        }
        missing = required - set(parsed)
        if missing:
            raise ValueError(f"AI response missing keys: {sorted(missing)}")
        parsed["generated_by"] = "ai"
        return parsed

    def _deliverables(self, opp: NormalizedOpportunity) -> list[str]:
        text = f"{opp.title} {opp.description}".lower()
        deliverables = []
        if any(term in text for term in ("software", "application", "portal", "dashboard")):
            deliverables.append("Software or platform delivery")
        if any(term in text for term in ("help desk", "support", "managed services")):
            deliverables.append("IT support operations")
        if any(term in text for term in ("laptop", "desktop", "hardware", "server")):
            deliverables.append("Hardware supply, staging, or deployment")
        if any(term in text for term in ("repair", "maintenance", "diagnostic")):
            deliverables.append("Repair or maintenance services")
        return deliverables or ["Requirements need human review"]

    def _missing(self, opp: NormalizedOpportunity) -> list[str]:
        missing = []
        if not opp.response_deadline:
            missing.append("Response deadline")
        if not opp.description or opp.description == opp.title:
            missing.append("Detailed scope description")
        if not opp.set_aside_code and not opp.set_aside_description:
            missing.append("Set-aside eligibility")
        if not opp.place_of_performance.get("state"):
            missing.append("Place of performance")
        return missing

    def _projects(self, opp: NormalizedOpportunity) -> list[str]:
        text = f"{opp.title} {opp.description}".lower()
        projects = []
        if any(term in text for term in ("portal", "workflow", "case management", "dashboard")):
            projects.extend(["District_TG", "Governance_TG", "Biz_TG"])
        if any(term in text for term in ("compliance", "audit", "governance", "policy")):
            projects.append("Governance_TG")
        if any(term in text for term in ("website", "intake", "customer portal")):
            projects.append("Computer_TG website and portal workflows")
        return sorted(set(projects)) or ["Computer_TG operations experience"]

    def _questions(self, opp: NormalizedOpportunity, score: ScoreResult) -> list[str]:
        questions = []
        if score.pursuit_model in {"Teaming Candidate", "Prime With Subcontractor"}:
            questions.append("Which partner capability would close the delivery or past-performance gap?")
        if not opp.resource_links:
            questions.append("Are attachments available on SAM.gov that clarify requirements?")
        if score.recommendation in {"PURSUE", "REVIEW"}:
            questions.append("Can CTG prepare a compliant response before the deadline?")
        return questions
