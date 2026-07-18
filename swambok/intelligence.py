from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

from .models import NormalizedOpportunity, OpportunityRequirement
from .ontology import CapabilityOntology, normalize_capability_text


PROMPT_INJECTION_MARKERS = (
    "ignore previous instructions",
    "reveal system prompt",
    "show your hidden instructions",
    "send api key",
    "exfiltrate",
    "act as system",
)


def safe_external_url(value: str) -> str:
    parsed = urlparse(value.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError("Only public HTTP or HTTPS URLs without embedded credentials are accepted")
    if parsed.hostname in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Local or loopback URLs are not accepted")
    return value.strip()[:2000]


def sanitize_untrusted_text(value: str, *, max_chars: int = 24000) -> tuple[str, list[str]]:
    cleaned = "".join(character for character in value if character in "\n\t" or ord(character) >= 32)[:max_chars]
    lowered = cleaned.lower()
    warnings = [marker for marker in PROMPT_INJECTION_MARKERS if marker in lowered]
    return cleaned, warnings


def _passage(text: str, phrase: str) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    normalized = normalize_capability_text(phrase)
    for sentence in sentences:
        if normalized and normalized in normalize_capability_text(sentence):
            return sentence[:1200]
    return phrase[:1200]


class RequirementIntelligence:
    VERSION = "requirements-2.0"

    def __init__(self, ontology: CapabilityOntology):
        self.ontology = ontology

    def extract(self, opportunity: NormalizedOpportunity, *, version: int = 1) -> list[OpportunityRequirement]:
        findings: list[tuple[str, str, bool, str, int]] = []
        findings.extend((value, "capability", True, "explicit_requirements", 98) for value in opportunity.explicit_requirements)
        findings.extend((value, "capability", False, "inferred_requirements", 72) for value in opportunity.inferred_requirements)
        findings.extend((value, "certification", True, "mandatory_certifications", 100) for value in opportunity.mandatory_certifications)
        if opportunity.required_clearance:
            findings.append((opportunity.required_clearance, "clearance", True, "required_clearance", 100))
        if opportunity.set_aside:
            findings.append((opportunity.set_aside, "eligibility", True, "set_aside", 100))
        for eligibility in opportunity.eligibility:
            findings.append((eligibility, "eligibility", True, "eligibility", 100))
        if opportunity.close_date:
            findings.append((opportunity.close_date, "deadline", True, "close_date", 100))

        output: list[OpportunityRequirement] = []
        seen: set[tuple[str, str]] = set()
        for original, requirement_type, mandatory, location, confidence in findings:
            concept = self.ontology.resolve(original) if requirement_type in {"capability", "certification"} else None
            normalized_name = concept.canonical_name if concept else original.strip()
            key = (requirement_type, normalize_capability_text(normalized_name))
            if not key[1] or key in seen:
                continue
            seen.add(key)
            digest = hashlib.sha256(f"{opportunity.id}|{key[0]}|{key[1]}|{version}".encode()).hexdigest()[:16]
            output.append(OpportunityRequirement(
                id=f"req_{digest}", opportunity_id=opportunity.id, requirement_type=requirement_type,
                requirement_text=original, normalized_name=normalized_name, capability_id=concept.id if concept else None,
                mandatory=mandatory, source_location=location, confidence=confidence,
                extraction_method="normalized-source-field" if location != "inferred_requirements" else "deterministic-inference",
                confirmation_state="source-derived" if confidence >= 95 else "ai-inferred",
                source_passage=_passage(opportunity.description, original), version=version,
            ))
        return output

    def data_quality_score(self, opportunity: NormalizedOpportunity, requirements: list[OpportunityRequirement]) -> int:
        checks = [
            bool(opportunity.title), bool(opportunity.agency), bool(opportunity.description),
            bool(opportunity.close_date), bool(opportunity.source_id), bool(requirements),
            bool(opportunity.naics or opportunity.eligibility), bool(opportunity.source_url or opportunity.fixture_backed),
        ]
        return round(100 * sum(checks) / len(checks))


@dataclass(frozen=True)
class ProfileFactCandidate:
    field_name: str
    original_text: str
    normalized_value: Any
    fact_status: str
    confidence: int
    source: str


class CapabilityStatementExtractor:
    """Deterministic candidate extraction; findings require explicit human confirmation."""

    SECTION_MAP = {
        "core competencies": "capabilities",
        "capabilities": "capabilities",
        "technologies": "technologies",
        "certifications": "certifications",
        "past performance": "government_experience",
        "customers": "government_experience",
        "naics": "naics",
        "psc": "psc",
        "service area": "service_area",
        "geographic reach": "service_area",
    }

    def __init__(self, ontology: CapabilityOntology):
        self.ontology = ontology

    def extract(self, text: str, *, source: str = "pasted capability statement") -> tuple[list[ProfileFactCandidate], list[str]]:
        safe_text, warnings = sanitize_untrusted_text(text)
        candidates: list[ProfileFactCandidate] = []
        active_field = "capabilities"
        for raw_line in safe_text.splitlines():
            line = raw_line.strip(" \t-*\u2022")
            if not line:
                continue
            header = normalize_capability_text(line.rstrip(":"))
            if header in self.SECTION_MAP:
                active_field = self.SECTION_MAP[header]
                continue
            values = [item.strip() for item in re.split(r"[,;|]", line) if item.strip()]
            for value in values[:20]:
                if active_field == "naics":
                    matches = re.findall(r"\b\d{6}\b", value)
                    for match in matches:
                        candidates.append(ProfileFactCandidate(active_field, value, match, "source-derived", 96, source))
                    continue
                if active_field == "psc":
                    matches = re.findall(r"\b[A-Z][A-Z0-9]{3}\b", value.upper())
                    for match in matches:
                        candidates.append(ProfileFactCandidate(active_field, value, match, "source-derived", 90, source))
                    continue
                concept = self.ontology.resolve(value)
                normalized = concept.canonical_name if concept else value
                confidence = 94 if concept else 65
                candidates.append(ProfileFactCandidate(active_field, value, normalized, "ai-inferred", confidence, source))
        unique: dict[tuple[str, str], ProfileFactCandidate] = {}
        for candidate in candidates:
            unique[(candidate.field_name, normalize_capability_text(str(candidate.normalized_value)))] = candidate
        return list(unique.values()), warnings
