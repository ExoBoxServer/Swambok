from __future__ import annotations

import re


FAMILIES = ("PROCUREMENT", "GRANT", "SBA_PROGRAM", "COLLABORATION")

LANES = {
    "PROCUREMENT": {"label": "Contracts", "short": "Contract lane", "tone": "contract"},
    "GRANT": {"label": "Grants", "short": "Grant lane", "tone": "grant"},
    "SBA_PROGRAM": {"label": "SBA Programs", "short": "SBA lane", "tone": "sba"},
    "COLLABORATION": {"label": "Partners", "short": "Marketplace lane", "tone": "collaboration"},
}

PROCUREMENT_SUBTYPES = {
    "request for proposals": "RFP", "rfp": "RFP", "request for quotations": "RFQ", "rfq": "RFQ",
    "request for information": "RFI", "rfi": "RFI", "sources sought": "SOURCES_SOUGHT",
    "special notice": "SPECIAL_NOTICE", "presolicitation": "PRESOLICITATION",
    "combined synopsis solicitation": "COMBINED_SYNOPSIS_SOLICITATION",
    "subcontracting": "SUBCONTRACTING_NOTICE",
}

GRANT_SUBTYPES = {
    "cooperative agreement": "COOPERATIVE_AGREEMENT", "formula": "FORMULA_GRANT",
    "research": "RESEARCH_GRANT", "challenge": "CHALLENGE", "discretionary": "DISCRETIONARY_GRANT",
}

SBA_SUBTYPES = {
    "certification": "CERTIFICATION", "financing": "FINANCING", "loan": "FINANCING",
    "counseling": "COUNSELING", "mentor protege": "MENTOR_PROTEGE", "mentor protege program": "MENTOR_PROTEGE",
    "subcontracting": "SUBCONTRACTING", "export": "EXPORT_ASSISTANCE", "disaster": "DISASTER_ASSISTANCE",
    "business development": "BUSINESS_DEVELOPMENT",
}

COLLABORATION_SUBTYPES = {
    "prime looking for sub": "PRIME_LOOKING_FOR_SUB", "sub looking for prime": "SUB_LOOKING_FOR_PRIME",
    "independent developer": "INDEPENDENT_DEVELOPER", "technical specialist": "TECHNICAL_SPECIALIST",
    "consultant": "CONSULTANT", "business partner": "BUSINESS_PARTNER", "teaming": "TEAMING_REQUEST",
}


def _normalized(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def _lookup(value: str, mapping: dict[str, str], default: str = "OTHER") -> str:
    normalized = _normalized(value)
    for phrase, subtype in mapping.items():
        if phrase in normalized:
            return subtype
    return default


def classify_opportunity(kind: str, source_type: str, family: str | None = None, subtype: str = "") -> tuple[str, str]:
    if family in FAMILIES and subtype:
        return family, subtype
    normalized_kind = _normalized(kind)
    normalized_type = _normalized(source_type)
    if family in FAMILIES:
        resolved_family = family
    elif normalized_kind == "grant":
        resolved_family = "GRANT"
    elif normalized_kind in {"teaming", "collaboration"}:
        resolved_family = "COLLABORATION"
    elif normalized_kind in {"sba", "sba program"} or "sba" in normalized_type:
        resolved_family = "SBA_PROGRAM"
    else:
        resolved_family = "PROCUREMENT"
    mappings = {
        "PROCUREMENT": PROCUREMENT_SUBTYPES,
        "GRANT": GRANT_SUBTYPES,
        "SBA_PROGRAM": SBA_SUBTYPES,
        "COLLABORATION": COLLABORATION_SUBTYPES,
    }
    return resolved_family, subtype or _lookup(source_type, mappings[resolved_family])


def lane_for_family(family: str) -> str:
    return family if family in FAMILIES else "PROCUREMENT"

