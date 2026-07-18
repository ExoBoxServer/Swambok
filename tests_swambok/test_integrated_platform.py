from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from swambok.db import Database
from swambok.evaluation import DecisionEngine, merge_profiles
from swambok.matching import CollaboratorMatcher
from swambok.models import NormalizedOpportunity, ProfileSnapshot
from swambok.repository import Repository
from swambok.team_assembly import TeamAssemblyEngine
from swambok.taxonomy import classify_opportunity
from tests_swambok.conftest import login_as


def _catalog(settings):
    cases = json.loads((settings.fixture_dir / "integration_evaluation_set.json").read_text())
    assert [case["id"] for case in cases] == [f"{index:02d}-" + case["id"].split("-", 1)[1] for index, case in enumerate(cases, 1)]
    return {case["id"]: case for case in cases}


def _fixtures(settings):
    opportunities = {item["id"]: NormalizedOpportunity.model_validate(item) for item in json.loads((settings.fixture_dir / "opportunities.json").read_text())}
    profiles = {item["id"]: ProfileSnapshot.model_validate(item) for item in json.loads((settings.fixture_dir / "profiles.json").read_text())}
    return opportunities, profiles


def _profile(base: ProfileSnapshot, identity: str, **changes) -> ProfileSnapshot:
    payload = base.model_dump(mode="json")
    payload.update({"id": identity, "display_name": identity, **changes})
    return ProfileSnapshot.model_validate(payload)


def _opportunity(base: NormalizedOpportunity, identity: str, **changes) -> NormalizedOpportunity:
    payload = base.model_dump(mode="json")
    payload.update({"id": identity, "source_id": identity, **changes})
    return NormalizedOpportunity.model_validate(payload)


def test_catalog_has_twenty_representative_cases(sw_settings):
    cases = _catalog(sw_settings)
    assert len(cases) == 20
    assert {case["category"] for case in cases.values()} == {"evaluation", "matching", "team", "security", "persistence"}


def test_taxonomy_normalizes_source_types_without_calling_every_notice_an_rfp():
    assert classify_opportunity("contract", "Request for Proposals") == ("PROCUREMENT", "RFP")
    assert classify_opportunity("contract", "Sources Sought") == ("PROCUREMENT", "SOURCES_SOUGHT")
    assert classify_opportunity("grant", "Cooperative Agreement") == ("GRANT", "COOPERATIVE_AGREEMENT")
    assert classify_opportunity("future", "SBA financing readiness", "SBA_PROGRAM") == ("SBA_PROGRAM", "FINANCING")
    assert classify_opportunity("teaming", "Independent developer") == ("COLLABORATION", "INDEPENDENT_DEVELOPER")


def test_evaluation_cases_01_through_09_and_18_20(sw_settings):
    cases = _catalog(sw_settings)
    opportunities, profiles = _fixtures(sw_settings)
    engine = DecisionEngine()
    primary = profiles["profile-northstar"]

    observed = {}
    observed["01-procurement-ready"] = engine.evaluate(opportunities["sam-civic-data-platform"], primary)
    observed["02-procurement-partner"] = engine.evaluate(opportunities["sam-zero-trust-modernization"], primary)
    observed["03-set-aside-failure"] = engine.evaluate(_opportunity(opportunities["sam-civic-data-platform"], "set-aside", set_aside="8(a) Small Business"), primary)
    observed["04-mandatory-unclear"] = engine.evaluate(opportunities["sam-early-market-research"], primary)
    grant_ready = _profile(primary, "grant-ready", capabilities=[*primary.capabilities, "Community partnership"])
    observed["05-grant-success"] = engine.evaluate(opportunities["grant-ai-workforce"], grant_ready)
    observed["06-grant-ineligible"] = engine.evaluate(opportunities["grant-university-only"], primary)
    grant_partner_ready = _profile(primary, "grant-partner-ready", capabilities=[*primary.capabilities, "Community engagement", "Digital service delivery", "Partnership governance"])
    observed["07-grant-partner"] = engine.evaluate(opportunities["grant-community-resilience"], grant_partner_ready)
    observed["08-sba-cert-docs"] = engine.evaluate(opportunities["sba-eight-a-readiness"], primary)
    observed["09-sba-finance-unknown"] = engine.evaluate(opportunities["sba-working-capital-readiness"], primary)
    observed["18-expired-opportunity"] = engine.evaluate(opportunities["sam-expired-cyber"], primary)
    observed["20-low-confidence-review"] = engine.evaluate(opportunities["sam-early-market-research"], primary)

    for case_id, evaluation in observed.items():
        expected = cases[case_id]["expected"]
        assert evaluation.recommendation.value == expected["recommendation"]
        if "eligibility" in expected:
            assert evaluation.eligibility_state == expected["eligibility"]
        if "confidence_max" in expected:
            assert evaluation.confidence_score <= expected["confidence_max"]
        if "missing" in expected:
            assert expected["missing"] in [gap.capability for gap in evaluation.capability_gaps if gap.status == "missing"]
        if "unknown_contains" in expected:
            assert any(expected["unknown_contains"].lower() in value.lower() for value in evaluation.unknowns)
        if "evidence_rule" in expected:
            assert expected["evidence_rule"] in {item.rule_id for item in evaluation.evidence}


def test_matching_cases_10_through_13_reject_noise_and_respect_availability(sw_settings):
    cases = _catalog(sw_settings)
    opportunities, profiles = _fixtures(sw_settings)
    engine = DecisionEngine()
    primary = profiles["profile-northstar"]
    opportunity = _opportunity(
        opportunities["sam-civic-data-platform"], "single-api-gap",
        explicit_requirements=["API integration"], inferred_requirements=[], technologies=[], remote_allowed=True,
    )
    without_api = _profile(primary, "primary-with-gap", capabilities=["Software engineering"], technologies=["Python"])
    evaluation = engine.evaluate(opportunity, without_api)
    candidates = {
        "10-developer-exact-gap": _profile(profiles["profile-maya"], "exact-developer", capabilities=["API integration"], availability="Available", verification_state="demo-confirmed"),
        "11-keyword-false-positive": _profile(profiles["profile-maya"], "keyword-only", capabilities=["Integration strategy writing"], technologies=["API documentation"], availability="Available"),
        "12-redundant-business": _profile(profiles["profile-sentinel"], "redundant-business", capabilities=["Software engineering"], technologies=["Python"], availability="Available"),
        "13-unavailable-collaborator": _profile(profiles["profile-maya"], "unavailable-developer", capabilities=["API integration"], availability="Unavailable until 2027"),
    }
    for case_id, candidate in candidates.items():
        match = CollaboratorMatcher(engine).match(opportunity, without_api, evaluation, [candidate])[0]
        expected = cases[case_id]["expected"]
        assert match.recommendation == expected["recommendation"]
        if "adds" in expected:
            assert expected["adds"] in match.capabilities_added
        if "adds_count" in expected:
            assert len(match.capabilities_added) == expected["adds_count"]
        if expected.get("timing"):
            assert match.timing_concerns
        assert match.matching_rule_version == "matching-rules-3.0"
        assert match.input_hash


def test_team_cases_14_and_15_close_capabilities_but_not_eligibility(sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    engine = DecisionEngine()
    primary = _profile(profiles["profile-northstar"], "team-primary", capabilities=["Software engineering"], technologies=[])
    opportunity = _opportunity(opportunities["sam-civic-data-platform"], "two-gap", explicit_requirements=["API integration", "Zero Trust engineering"], inferred_requirements=[], technologies=[])
    evaluation = engine.evaluate(opportunity, primary)
    api_member = _profile(profiles["profile-maya"], "api-member", capabilities=["API integration"], availability="Available")
    security_member = _profile(profiles["profile-sentinel"], "security-member", capabilities=["Zero Trust engineering"], availability="Available")
    proposals = TeamAssemblyEngine(engine).propose(opportunity, primary, evaluation, [api_member, security_member], limit=10)
    complete = next(item for item in proposals if set(item.member_profile_ids) == {"api-member", "security-member"})
    assert complete.gaps_remaining == []
    assert len(complete.member_profile_ids) == 2

    blocked = _opportunity(opportunity, "blocked-team", set_aside="8(a) Small Business")
    combined = engine.evaluate(blocked, merge_profiles(primary, [api_member, security_member]))
    assert combined.recommendation.value == "PASS"
    assert combined.eligibility_state == "ineligible"
    assert combined.fit_score >= 15


def test_lane_activation_extensions_switching_and_private_separation(sw_db, sw_settings):
    repo = Repository(sw_db, sw_settings)
    token, _ = repo.create_session("user-owner")
    context = repo.context_for_session(token)
    assert context and context["active_lane"] == "PROCUREMENT"
    repo.set_active_lane(context, "GRANT")
    assert repo.context_for_session(token)["active_lane"] == "GRANT"
    repo.update_lane_extension(context, "GRANT", {"mission_areas": ["Workforce"]}, {"fiscal_notes": "private"})
    public = repo.profile("profile-northstar")
    owned = repo.owned_profile(context)
    assert "private" not in public.lane_extensions["GRANT"]
    assert owned.lane_extensions["GRANT"]["private"]["fiscal_notes"] == "private"
    with pytest.raises(ValueError):
        repo.set_active_lane(context, "NOT_A_LANE")


def test_organization_switch_is_membership_scoped(sw_db, sw_settings):
    repo = Repository(sw_db, sw_settings)
    token, _ = repo.create_session("user-owner")
    context = repo.context_for_session(token)
    with pytest.raises(PermissionError):
        repo.set_active_organization(context, "org-sentinel")
    sw_db.execute("INSERT INTO memberships(user_id,organization_id,role) VALUES('user-owner','org-sentinel','member')")
    repo.set_active_organization(context, "org-sentinel")
    assert repo.context_for_session(token)["organization_id"] == "org-sentinel"


def test_connection_and_pursuit_state_machines_reject_invalid_jumps(sw_db, sw_settings):
    repo = Repository(sw_db, sw_settings)
    owner = {"organization_id": "org-northstar", "user_id": "user-owner"}
    request_id = repo.create_connection_request(owner, "profile-sentinel", "sam-zero-trust-modernization", "Security pursuit", "Security lead", ["Zero Trust engineering"])
    with pytest.raises(PermissionError):
        repo.create_team(owner, "sam-zero-trust-modernization", "Unauthorized", ["profile-sentinel"])
    repo.respond_connection({"organization_id": "org-sentinel", "user_id": "user-partner"}, request_id, "accepted")
    team_id = repo.create_team(owner, "sam-zero-trust-modernization", "Authorized", ["profile-sentinel"])
    evaluation = repo.latest_evaluation("org-northstar", "sam-zero-trust-modernization")
    pursuit_id = repo.create_or_get_pursuit(owner, "sam-zero-trust-modernization", team_id, evaluation.id, [])
    with pytest.raises(ValueError):
        repo.transition_pursuit(owner, pursuit_id, "SUBMITTED")
    repo.transition_pursuit(owner, pursuit_id, "GO_NO_GO")
    repo.transition_pursuit(owner, pursuit_id, "GO")
    state = sw_db.one("SELECT workflow_state,status FROM pursuits WHERE id=?", (pursuit_id,))
    assert state["workflow_state"] == "GO" and state["status"] == "go"
    with pytest.raises(Exception):
        sw_db.execute("UPDATE pursuits SET workflow_state='AWARDED' WHERE id=?", (pursuit_id,))


def test_match_persistence_feedback_and_tenant_boundary(client, sw_db, sw_settings):
    opportunities, profiles = _fixtures(sw_settings)
    repo = Repository(sw_db, sw_settings)
    engine = DecisionEngine()
    opportunity = opportunities["sam-zero-trust-modernization"]
    primary = profiles["profile-northstar"]
    evaluation = engine.evaluate(opportunity, primary)
    matches = CollaboratorMatcher(engine).match(opportunity, primary, evaluation, [profiles["profile-sentinel"]])
    repo.save_match_records("org-northstar", opportunity, primary, matches)
    row = sw_db.one("SELECT * FROM match_records WHERE organization_id='org-northstar'")
    assert row and row["matching_rule_version"] == "matching-rules-3.0"
    csrf = login_as(client, "owner")
    response = client.post(
        f"/api/matches/{row['id']}/feedback",
        json={"feedback_type": "FALSE_POSITIVE", "reason": "Evidence needs correction", "proposed_fact": {}},
        headers={"X-CSRF-Token": csrf},
    )
    assert response.status_code == 200
    assert sw_db.one("SELECT id FROM match_feedback WHERE id=?", (response.json()["feedback_id"],))
    with pytest.raises(PermissionError):
        repo.record_match_feedback({"organization_id": "org-sentinel", "user_id": "user-partner"}, row["id"], "REJECT_REASON", "Not our match", {})


def test_security_cases_16_17_and_amendment_case_19(client, sw_db, sw_settings):
    login_as(client, "owner")
    owner = {"organization_id": "org-northstar", "user_id": "user-owner"}
    repo = Repository(sw_db, sw_settings)
    evaluation = repo.latest_evaluation("org-northstar", "sam-civic-data-platform")
    pursuit_id = repo.create_or_get_pursuit(owner, "sam-civic-data-platform", None, evaluation.id, [])
    client.post("/logout")
    login_as(client, "partner")
    assert client.get(f"/pursuits/{pursuit_id}").status_code == 404
    public = repo.profile("profile-northstar").model_dump(mode="json")
    assert "private" not in json.dumps(public).lower()
    assert "ownership_characteristics" not in json.dumps(public)

    amended = repo.opportunity("sam-civic-data-platform").model_copy(
        update={"description": repo.opportunity("sam-civic-data-platform").description + " Amendment adds a new reporting requirement."}
    )
    assert repo.upsert_opportunity(amended) == "amended"
    assert sw_db.one("SELECT stale FROM evaluations WHERE id=?", (evaluation.id,))["stale"] == 1


def test_fresh_and_validated_schema_upgrade_to_version_five(tmp_path: Path, sw_settings):
    fresh = Database(tmp_path / "fresh.db", sw_settings.migrations_dir)
    fresh.migrate()
    assert fresh.one("SELECT MAX(version) version FROM schema_migrations")["version"] == 5
    assert fresh.one("SELECT name FROM pragma_table_info('sessions') WHERE name='active_organization_id'")

    legacy_dir = tmp_path / "legacy-migrations"
    legacy_dir.mkdir()
    for path in sorted(sw_settings.migrations_dir.glob("*.sql"))[:4]:
        (legacy_dir / path.name).write_text(path.read_text())
    upgraded = Database(tmp_path / "upgrade.db", legacy_dir)
    upgraded.migrate()
    (legacy_dir / "005_integrated_platform.sql").write_text((sw_settings.migrations_dir / "005_integrated_platform.sql").read_text())
    upgraded.migrate()
    assert upgraded.one("SELECT MAX(version) version FROM schema_migrations")["version"] == 5
