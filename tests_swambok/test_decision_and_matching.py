from __future__ import annotations

import json

from swambok.evaluation import DecisionEngine, merge_profiles
from swambok.matching import CollaboratorMatcher
from swambok.models import NormalizedOpportunity, ProfileSnapshot


def _fixtures(sw_settings):
    opportunities = {item["id"]: NormalizedOpportunity.model_validate(item) for item in json.loads((sw_settings.fixture_dir / "opportunities.json").read_text())}
    profiles = {item["id"]: ProfileSnapshot.model_validate(item) for item in json.loads((sw_settings.fixture_dir / "profiles.json").read_text())}
    return opportunities, profiles


def test_labeled_evaluation_set(sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    labels = json.loads((sw_settings.fixture_dir / "evaluation_set.json").read_text())
    engine = DecisionEngine()
    observed = {item["opportunity_id"]: engine.evaluate(opportunities[item["opportunity_id"]], profiles["profile-northstar"]).recommendation.value for item in labels}
    assert observed == {item["opportunity_id"]: item["expected"] for item in labels}


def test_hard_gate_precedes_score(sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    evaluation = DecisionEngine().evaluate(opportunities["grant-university-only"], profiles["profile-northstar"])
    assert evaluation.recommendation.value == "PASS"
    assert evaluation.fit_score <= 15
    assert "applicant types" in evaluation.hard_blockers[0]


def test_missing_data_reduces_confidence_and_forces_review(sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    complete = DecisionEngine().evaluate(opportunities["sam-civic-data-platform"], profiles["profile-northstar"])
    incomplete = DecisionEngine().evaluate(opportunities["sam-early-market-research"], profiles["profile-northstar"])
    assert incomplete.recommendation.value == "REVIEW"
    assert incomplete.confidence_score < complete.confidence_score
    assert len(incomplete.unknowns) >= 3


def test_capability_gap_distinguishes_satisfied_and_missing(sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    evaluation = DecisionEngine().evaluate(opportunities["sam-zero-trust-modernization"], profiles["profile-northstar"])
    statuses = {gap.capability: gap.status for gap in evaluation.capability_gaps}
    assert statuses["Cloud architecture"] == "satisfied"
    assert statuses["Zero Trust engineering"] == "missing"
    assert evaluation.evidence
    assert evaluation.evaluation_version == "swambok-rules-1.0"


def test_opportunity_specific_match_closes_gaps(sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    engine = DecisionEngine()
    opportunity = opportunities["sam-zero-trust-modernization"]
    primary = profiles["profile-northstar"]
    evaluation = engine.evaluate(opportunity, primary)
    matches = CollaboratorMatcher(engine).match(opportunity, primary, evaluation, [profiles["profile-sentinel"], profiles["profile-maya"]])
    assert matches[0].profile_id == "profile-sentinel"
    assert "Zero Trust engineering" in matches[0].capabilities_added
    combined = engine.evaluate(opportunity, merge_profiles(primary, [profiles["profile-sentinel"]]))
    assert combined.fit_score > evaluation.fit_score
    assert not [gap for gap in combined.capability_gaps if gap.status == "missing"]
    assert combined.recommendation.value == "PURSUE"


def test_unknowns_are_not_converted_to_negative_claims(sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    evaluation = DecisionEngine().evaluate(opportunities["sam-early-market-research"], profiles["profile-northstar"])
    assert "Response or closing deadline is not available." in evaluation.unknowns
    assert all("deadline has passed" not in blocker.lower() for blocker in evaluation.hard_blockers)
