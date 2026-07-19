from __future__ import annotations

from pathlib import Path

import pytest

from swambok.repository import Repository
from swambok.security import hash_password, verify_password


def test_setup_script_runs_commands_from_project_root():
    script = (Path(__file__).parents[1] / "scripts" / "setup.ps1").read_text(encoding="utf-8")
    change_directory = script.index("Set-Location -LiteralPath $projectRoot")
    migrate = script.index("-m swambok migrate")
    assert change_directory < migrate


def test_password_hashing_round_trip():
    encoded = hash_password("Correct horse battery staple")
    assert "Correct horse" not in encoded
    assert verify_password("Correct horse battery staple", encoded)
    assert not verify_password("wrong", encoded)


def test_decision_is_persisted_with_audit(sw_db, sw_settings):
    repo = Repository(sw_db, sw_settings)
    context = {"organization_id": "org-northstar", "user_id": "user-owner"}
    evaluation = repo.latest_evaluation("org-northstar", "sam-hardware-fleet")
    repo.record_decision(context, "sam-hardware-fleet", "PASS", evaluation.fit_score, evaluation.evaluation_version, {"surface": "test"})
    assert sw_db.one("SELECT action FROM decisions WHERE organization_id='org-northstar'")["action"] == "PASS"
    assert sw_db.one("SELECT action FROM audit_events WHERE object_id='sam-hardware-fleet'")["action"] == "decision.recorded"


def test_connection_response_requires_target_authorization(sw_db, sw_settings):
    repo = Repository(sw_db, sw_settings)
    owner = {"organization_id": "org-northstar", "user_id": "user-owner"}
    connection_id = repo.create_connection_request(owner, "profile-sentinel", "sam-zero-trust-modernization", "Join this pursuit", "Security lead", ["Zero Trust engineering"])
    with pytest.raises(PermissionError):
        repo.respond_connection(owner, connection_id, "accepted")
    partner = {"organization_id": "org-sentinel", "user_id": "user-partner"}
    repo.respond_connection(partner, connection_id, "accepted")
    assert repo.connection(connection_id)["status"] == "accepted"


def test_tenant_isolation_on_pursuit(sw_db, sw_settings):
    repo = Repository(sw_db, sw_settings)
    owner = {"organization_id": "org-northstar", "user_id": "user-owner"}
    evaluation = repo.latest_evaluation("org-northstar", "sam-civic-data-platform")
    pursuit_id = repo.create_or_get_pursuit(owner, "sam-civic-data-platform", None, evaluation.id, [])
    outsider = {"organization_id": "org-sentinel", "user_id": "user-partner"}
    assert repo.pursuit(outsider, pursuit_id) is None
    with pytest.raises(PermissionError):
        repo.update_pursuit_status(outsider, pursuit_id, "go")


def test_private_profile_details_are_separate(sw_db):
    row = sw_db.one("SELECT public_summary_json,private_details_json FROM profiles WHERE id='profile-sentinel'")
    assert "Available after accepted connection" not in row["public_summary_json"]
    assert "Available after accepted connection" in row["private_details_json"]
