from __future__ import annotations

from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from .taxonomy import classify_opportunity


class OpportunityKind(str, Enum):
    CONTRACT = "contract"
    GRANT = "grant"
    TEAMING = "teaming"
    FUTURE = "future"


class OpportunityFamily(str, Enum):
    PROCUREMENT = "PROCUREMENT"
    GRANT = "GRANT"
    SBA_PROGRAM = "SBA_PROGRAM"
    COLLABORATION = "COLLABORATION"


class Recommendation(str, Enum):
    PURSUE = "PURSUE"
    TEAM = "TEAM"
    REVIEW = "REVIEW"
    PASS = "PASS"


class DecisionAction(str, Enum):
    PASS = "PASS"
    SAVE = "SAVE"
    REVIEW = "REVIEW"
    PURSUE = "PURSUE"
    TEAM_UP = "TEAM_UP"


class Evidence(BaseModel):
    finding: str
    profile_fact: str = ""
    opportunity_fact: str = ""
    source_field: str
    rule_id: str


class CapabilityConcept(BaseModel):
    id: str
    canonical_name: str
    aliases: list[str] = Field(default_factory=list)
    category: str
    description: str = ""
    parent_id: str | None = None
    related_technologies: list[str] = Field(default_factory=list)
    naics: list[str] = Field(default_factory=list)
    psc: list[str] = Field(default_factory=list)


class OpportunityRequirement(BaseModel):
    id: str
    opportunity_id: str
    requirement_type: str = "capability"
    requirement_text: str
    normalized_name: str
    capability_id: str | None = None
    mandatory: bool = False
    source_location: str
    source_document_id: str | None = None
    confidence: int = Field(ge=0, le=100)
    extraction_method: str
    confirmation_state: str = "source-derived"
    source_passage: str = ""
    version: int = 1


class ScoreComponent(BaseModel):
    category: str
    score: int = Field(ge=0, le=100)
    weight: int = Field(ge=0, le=100)
    explanation: str


class SensitivityFactor(BaseModel):
    change: str
    expected_effect: str
    estimated_fit_delta: int = 0
    estimated_readiness_delta: int = 0
    evidence_basis: str


class CapabilityGap(BaseModel):
    capability: str
    status: Literal["satisfied", "partial", "missing", "unknown"]
    mandatory: bool = False
    source: Literal["explicit", "inferred"] = "explicit"
    evidence: str = ""


class NormalizedOpportunity(BaseModel):
    id: str
    source: str
    source_id: str
    kind: OpportunityKind
    title: str
    agency: str
    office: str = ""
    solicitation_number: str = ""
    opportunity_type: str = ""
    status: str = "active"
    posted_date: str = ""
    close_date: str = ""
    description: str = ""
    source_url: str = ""
    naics: list[str] = Field(default_factory=list)
    psc: list[str] = Field(default_factory=list)
    set_aside: str = ""
    eligibility: list[str] = Field(default_factory=list)
    location: str = ""
    remote_allowed: bool | None = None
    award_floor: int | None = None
    award_ceiling: int | None = None
    estimated_funding: int | None = None
    expected_awards: int | None = None
    funding_instrument: str = ""
    funding_category: str = ""
    cost_sharing: bool | None = None
    contacts: list[dict[str, Any]] = Field(default_factory=list)
    attachments: list[dict[str, Any]] = Field(default_factory=list)
    explicit_requirements: list[str] = Field(default_factory=list)
    inferred_requirements: list[str] = Field(default_factory=list)
    mandatory_certifications: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    required_clearance: str = ""
    source_specific: dict[str, Any] = Field(default_factory=dict)
    fixture_backed: bool = False
    freshness: str = ""
    family: OpportunityFamily | None = None
    subtype: str = ""
    classification_version: str = "taxonomy-1.0"
    contract_vehicle: str = ""
    period_of_performance: str = ""
    contract_type: str = ""
    evaluation_factors: list[str] = Field(default_factory=list)
    program_goals: list[str] = Field(default_factory=list)
    required_partners: list[str] = Field(default_factory=list)
    submission_components: list[str] = Field(default_factory=list)
    funding_period: str = ""
    benefits: list[str] = Field(default_factory=list)
    obligations: list[str] = Field(default_factory=list)
    documentation_requirements: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def normalize_taxonomy(self):
        family, subtype = classify_opportunity(self.kind.value, self.opportunity_type, self.family.value if self.family else None, self.subtype)
        self.family = OpportunityFamily(family)
        self.subtype = subtype
        return self


class ProfileSnapshot(BaseModel):
    id: str
    profile_type: Literal["organization", "professional"]
    display_name: str
    description: str = ""
    location: str = ""
    service_area: list[str] = Field(default_factory=list)
    organization_size: int | None = None
    sam_registered: bool | None = None
    naics: list[str] = Field(default_factory=list)
    psc: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    capabilities: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    industries: list[str] = Field(default_factory=list)
    government_experience: list[str] = Field(default_factory=list)
    commercial_experience: list[str] = Field(default_factory=list)
    preferred_agencies: list[str] = Field(default_factory=list)
    preferred_contract_min: int | None = None
    preferred_contract_max: int | None = None
    remote_delivery: bool | None = None
    clearance: str = ""
    excluded_work: list[str] = Field(default_factory=list)
    availability: str = ""
    collaboration_preferences: list[str] = Field(default_factory=list)
    verification_state: str = "self-declared"
    legal_name: str = ""
    website: str = ""
    employee_range: str = ""
    revenue_range: str = ""
    uei: str = ""
    cage_code: str = ""
    socioeconomic_designations: list[str] = Field(default_factory=list)
    insurance: list[str] = Field(default_factory=list)
    bonding_capacity: int | None = None
    preferred_opportunity_types: list[str] = Field(default_factory=list)
    geographic_preferences: list[str] = Field(default_factory=list)
    available_capacity: str = ""
    business_development_goals: list[str] = Field(default_factory=list)
    cloud_platforms: list[str] = Field(default_factory=list)
    engagement_preferences: list[str] = Field(default_factory=list)
    portfolio_links: list[str] = Field(default_factory=list)
    fact_status: dict[str, str] = Field(default_factory=dict)
    active_lanes: list[str] = Field(default_factory=lambda: ["PROCUREMENT", "GRANT", "COLLABORATION"])
    lane_extensions: dict[str, dict[str, Any]] = Field(default_factory=dict)
    contact_disclosure: str = "connected"
    capacity: str = ""
    risk_tolerance: str = "moderate"


class Evaluation(BaseModel):
    id: str
    opportunity_id: str
    profile_id: str
    recommendation: Recommendation
    fit_score: int = Field(ge=0, le=100)
    confidence_score: int = Field(ge=0, le=100)
    hard_blockers: list[str] = Field(default_factory=list)
    positive_factors: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)
    capability_gaps: list[CapabilityGap] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    recommended_next_action: str
    evaluation_version: str
    model_version: str = "deterministic"
    generated_by: Literal["deterministic", "ai-assisted"] = "deterministic"
    input_hash: str
    readiness_score: int = Field(default=0, ge=0, le=100)
    eligibility_state: Literal["eligible", "ineligible", "conditional", "unknown"] = "unknown"
    soft_blockers: list[str] = Field(default_factory=list)
    score_components: list[ScoreComponent] = Field(default_factory=list)
    sensitivity: list[SensitivityFactor] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    extraction_version: str = "requirements-1.0"
    evaluator_type: str = "rules"
    evaluated_at: str = ""
    stale: bool = False


class CollaboratorMatch(BaseModel):
    profile_id: str
    display_name: str
    profile_type: str
    compatibility_score: int = Field(ge=0, le=100)
    confidence_score: int = Field(ge=0, le=100)
    capabilities_added: list[str] = Field(default_factory=list)
    remaining_gaps: list[str] = Field(default_factory=list)
    shared_strengths: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    concerns: list[str] = Field(default_factory=list)
    explanation: str
    fit_delta: int = 0
    readiness_delta: int = 0
    certifications_added: list[str] = Field(default_factory=list)
    experience_added: list[str] = Field(default_factory=list)
    recommendation: Literal["STRONG_MATCH", "POSSIBLE_MATCH", "REVIEW", "NO_MATCH"] = "REVIEW"
    readiness_score: int = Field(default=0, ge=0, le=100)
    evidence: list[Evidence] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)
    timing_concerns: list[str] = Field(default_factory=list)
    recommended_role: str = "Specialist collaborator"
    recommended_next_action: str = "Review the evidence and availability before requesting a connection."
    eligibility_state: Literal["eligible", "ineligible", "conditional", "unknown"] = "unknown"
    matching_rule_version: str = "matching-rules-3.0"
    ontology_version: str = "capability-ontology-1.0"
    evaluation_version: str = "swambok-rules-2.0"
    model_version: str = "deterministic-rules"
    source_data_version: str = "normalized-opportunity-1.0"
    input_hash: str = ""


class TeamProposal(BaseModel):
    id: str
    objective: str
    member_profile_ids: list[str]
    member_names: list[str]
    proposed_roles: dict[str, str]
    capabilities_added: list[str] = Field(default_factory=list)
    certifications_added: list[str] = Field(default_factory=list)
    gaps_closed: list[str] = Field(default_factory=list)
    gaps_remaining: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)
    new_risks: list[str] = Field(default_factory=list)
    combined_fit: int
    combined_confidence: int
    combined_readiness: int
    explanation: str
