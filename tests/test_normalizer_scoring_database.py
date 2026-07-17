import json

from app.database import Database
from app.intelligence.normalizer import normalize_opportunity
from app.intelligence.profiles import ProfileStore
from app.intelligence.scoring import OpportunityScorer


def test_normalization_scoring_and_duplicate(settings_tmp, sam_record):
    profiles = ProfileStore(settings_tmp.root / "config")
    opp = normalize_opportunity(sam_record, profiles)
    assert opp.notice_id == "abc-123"
    assert opp.capability_lane == "software"
    assert opp.normalized_content_hash

    score = OpportunityScorer(profiles).score(opp)
    assert score.overall_score >= 70
    assert score.recommendation in {"PURSUE", "REVIEW"}
    assert score.alignment_model_version == "1.1"
    assert "capability_fit" in score.component_scores
    assert score.matched_capabilities

    db = Database(settings_tmp.database_path)
    db.initialize()
    scan_id = db.start_scan_run(10)
    opp_id, is_new, changes = db.upsert_opportunity(opp, scan_id)
    db.add_score(opp_id, scan_id, score)
    opp_id_2, is_new_2, changes_2 = db.upsert_opportunity(opp, scan_id)
    assert opp_id == opp_id_2
    assert is_new is True
    assert is_new_2 is False
    assert changes_2 == []


def test_deadline_change_detection(settings_tmp, sam_record):
    profiles = ProfileStore(settings_tmp.root / "config")
    db = Database(settings_tmp.database_path)
    db.initialize()
    scan_id = db.start_scan_run(10)
    first = normalize_opportunity(sam_record, profiles)
    db.upsert_opportunity(first, scan_id)
    changed_record = dict(sam_record)
    changed_record["responseDeadLine"] = "2026-08-20T17:00:00Z"
    second = normalize_opportunity(changed_record, profiles)
    _, is_new, changes = db.upsert_opportunity(second, scan_id)
    assert is_new is False
    assert any(change["change_type"] == "changed_response_deadline" for change in changes)


def test_hard_blocker_disqualifies(settings_tmp, sam_record):
    profiles = ProfileStore(settings_tmp.root / "config")
    blocked = dict(sam_record)
    blocked["description"] = "Custom software development. Active facility clearance required."
    opp = normalize_opportunity(blocked, profiles)
    score = OpportunityScorer(profiles).score(opp)
    assert score.recommendation == "DISQUALIFIED"
    assert score.overall_score < 30
