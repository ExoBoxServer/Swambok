from __future__ import annotations

import json
from pathlib import Path

from .config import Settings
from .db import Database, json_text, utc_now
from .evaluation import DecisionEngine
from .models import NormalizedOpportunity, ProfileSnapshot
from .repository import Repository
from .security import hash_password


DEMO_ACCOUNTS = {
    "owner@swambok.demo": ("user-owner", "Avery Morgan", "Demo!Owner2026", "user", "org-northstar", "owner"),
    "partner@swambok.demo": ("user-partner", "Jordan Reyes", "Demo!Partner2026", "user", "org-sentinel", "owner"),
    "developer@swambok.demo": ("user-developer", "Maya Chen", "Demo!Developer2026", "user", None, None),
    "admin@swambok.demo": ("user-admin", "Sam Okafor", "Demo!Admin2026", "admin", "org-northstar", "admin"),
}

ORGANIZATIONS = [
    ("org-northstar", "Northstar Codeworks", "northstar-codeworks"),
    ("org-sentinel", "Sentinel Ridge Security", "sentinel-ridge-security"),
    ("org-civic-ux", "Civic UX Lab", "civic-ux-lab"),
    ("org-fieldline", "Fieldline Logistics", "fieldline-logistics"),
]

PROFILE_OWNERS = {
    "profile-northstar": ("org-northstar", None),
    "profile-sentinel": ("org-sentinel", None),
    "profile-maya": (None, "user-developer"),
    "profile-civic-ux": ("org-civic-ux", None),
    "profile-fieldline": ("org-fieldline", None),
}


def _read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def reset_demo(db: Database) -> None:
    tables = [
        "workflow_transition_events", "match_feedback", "match_records", "sba_program_engagements",
        "capture_briefs", "notifications", "watches", "pursuit_questions", "pursuit_contacts",
        "pursuit_checkpoints", "pursuit_risks", "pursuit_requirements", "audit_events", "pursuit_notes",
        "pursuit_tasks", "pursuits", "team_members", "teams",
        "connection_requests", "saved_searches", "decisions", "evaluations", "profile_fact_candidates",
        "profile_capabilities", "profile_field_visibility", "reported_profiles", "opportunity_requirements", "source_documents", "opportunity_raw_payloads", "opportunity_amendments",
        "source_runs", "opportunities", "preference_profiles", "feature_flags", "login_attempts",
        "profile_lane_extensions", "organization_lanes", "profiles", "sessions", "memberships", "users", "organizations", "capability_aliases", "capability_concepts",
    ]
    with db.connect() as conn:
        for table in tables:
            conn.execute(f"DELETE FROM {table}")


def seed_demo(db: Database, settings: Settings, *, reset: bool = False) -> dict[str, int]:
    db.migrate()
    if reset:
        reset_demo(db)
    repo = Repository(db, settings)
    repo.ontology.seed(db)
    now = utc_now()
    with db.connect() as conn:
        for organization_id, name, slug in ORGANIZATIONS:
            conn.execute("INSERT OR IGNORE INTO organizations(id,name,slug,created_at) VALUES(?,?,?,?)", (organization_id, name, slug, now))
        for email, (user_id, display_name, password, role, organization_id, membership_role) in DEMO_ACCOUNTS.items():
            conn.execute("INSERT OR IGNORE INTO users(id,email,display_name,password_hash,role,active,created_at) VALUES(?,?,?,?,?,1,?)", (user_id, email, display_name, hash_password(password), role, now))
            if organization_id:
                conn.execute("INSERT OR IGNORE INTO memberships(user_id,organization_id,role) VALUES(?,?,?)", (user_id, organization_id, membership_role))

    profile_count = 0
    for raw in _read(settings.fixture_dir / "profiles.json"):
        profile = ProfileSnapshot.model_validate(raw)
        organization_id, user_id = PROFILE_OWNERS[profile.id]
        db.execute(
            """INSERT INTO profiles(id,profile_type,organization_id,user_id,display_name,public_summary_json,private_details_json,searchable,verification_state,created_at,updated_at)
               VALUES(?,?,?,?,?,?,?,1,?,?,?)
               ON CONFLICT(id) DO UPDATE SET display_name=excluded.display_name,public_summary_json=excluded.public_summary_json,
                 verification_state=excluded.verification_state,updated_at=excluded.updated_at""",
            (profile.id, profile.profile_type, organization_id, user_id, profile.display_name, json_text(profile.model_dump(mode="json")), json_text({"contact": "Available after accepted connection"}), profile.verification_state, now, now),
        )
        profile_count += 1
        if organization_id:
            for lane in profile.active_lanes:
                db.execute(
                    """INSERT OR REPLACE INTO organization_lanes(organization_id,lane,active,settings_json,activated_by_user_id,activated_at,updated_at)
                       VALUES(?,?,1,'{}',NULL,?,?)""",
                    (organization_id, lane, now, now),
                )
        for lane, details in profile.lane_extensions.items():
            public_details = {key: value for key, value in details.items() if key not in {"private", "completeness"}}
            private_details = details.get("private", {}) if isinstance(details, dict) else {}
            populated = sum(value not in (None, "", [], {}) for value in public_details.values())
            db.execute(
                """INSERT OR REPLACE INTO profile_lane_extensions(profile_id,lane,public_details_json,private_details_json,completeness,updated_by_user_id,updated_at)
                   VALUES(?,?,?,?,?,NULL,?)""",
                (profile.id, lane, json_text(public_details), json_text(private_details), min(100, populated * 12), now),
            )
        repo.sync_profile_capabilities(profile, fact_status="source-derived")
        for field_name, visibility in [("display_name", "public"), ("description", "public"), ("capabilities", "public"), ("technologies", "public"), ("certifications", "public"), ("government_experience", "public"), ("availability", "connected"), ("portfolio_links", "public"), ("uei", "organization-only"), ("cage_code", "connected")]:
            db.execute("INSERT OR REPLACE INTO profile_field_visibility(profile_id,field_name,visibility,updated_at) VALUES(?,?,?,?)", (profile.id, field_name, visibility, now))

    opportunity_count = 0
    engine = DecisionEngine()
    primary = repo.profile("profile-northstar")
    for raw in _read(settings.fixture_dir / "opportunities.json"):
        opportunity = NormalizedOpportunity.model_validate(raw)
        repo.upsert_opportunity(opportunity)
        if primary:
            repo.save_evaluation("org-northstar", engine.evaluate(opportunity, primary))
        opportunity_count += 1

    db.execute(
        """INSERT OR REPLACE INTO source_runs(id,source,mode,status,records,error_summary,started_at,completed_at,
           records_received,records_accepted,records_rejected,duplicate_count,schema_failures,stale_count)
           VALUES('run-demo-fixtures','fixture-catalog','fixture','success',?,NULL,?,?,?,?,0,0,0,0)""",
        (opportunity_count, now, now, opportunity_count, opportunity_count),
    )
    db.execute(
        "INSERT OR IGNORE INTO saved_searches(id,organization_id,owner_user_id,name,filters_json,created_at) VALUES('search-cloud','org-northstar','user-owner','Cloud and data pursuits',?,?)",
        (json_text({"keyword": "cloud", "kind": "contract"}), now),
    )
    current = db.one("SELECT content_hash FROM opportunities WHERE id='sam-zero-trust-modernization'")
    if current:
        db.execute(
            """INSERT OR IGNORE INTO opportunity_amendments(id,opportunity_id,sequence,source_updated_at,changed_fields_json,previous_hash,current_hash,summary,deadline_changed,requirements_changed,requires_human_review,created_at)
               VALUES('amd-demo-zero-trust','sam-zero-trust-modernization',1,'2026-07-16',?,?,?,?,1,1,1,?)""",
            (json_text(["close_date", "explicit_requirements"]), "fixture-prior-version", current["content_hash"], "Fixture amendment extended the deadline and clarified FedRAMP evidence requirements.", now),
        )
    for notification in [
        ("not-amendment", "amendment_posted", "Zero Trust notice amended", "Deadline and FedRAMP evidence language changed; current evaluation reflects the fixture amendment.", "opportunity", "sam-zero-trust-modernization"),
        ("not-deadline", "deadline_approaching", "Zero Trust response window", "The deterministic demo deadline is approaching its internal review window.", "opportunity", "sam-zero-trust-modernization"),
        ("not-match", "new_collaborator_match", "Security bridge available", "Sentinel Ridge Security closes three documented capability gaps.", "profile", "profile-sentinel"),
    ]:
        db.execute(
            "INSERT OR IGNORE INTO notifications(id,organization_id,user_id,event_type,title,body,object_type,object_id,fixture_backed,created_at) VALUES(?,'org-northstar','user-owner',?,?,?,?,?,1,?)",
            (*notification, now),
        )
    for name, enabled, description in [
        ("presentation_mode", 1, "Deterministic Build Week guided presentation mode."),
        ("live_ai_assistance", 0, "Credential-gated contextual model assistance."),
        ("external_delivery", 0, "Email, SMS, and webhook notification delivery."),
    ]:
        db.execute("INSERT OR REPLACE INTO feature_flags(name,enabled,description,updated_at) VALUES(?,?,?,?)", (name, enabled, description, now))
    return {"users": len(DEMO_ACCOUNTS), "organizations": len(ORGANIZATIONS), "profiles": profile_count, "opportunities": opportunity_count}
