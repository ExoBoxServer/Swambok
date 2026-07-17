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
        "audit_events", "pursuit_notes", "pursuit_tasks", "pursuits", "team_members", "teams",
        "connection_requests", "saved_searches", "decisions", "evaluations", "source_runs", "opportunities",
        "profiles", "sessions", "memberships", "users", "organizations",
    ]
    with db.connect() as conn:
        for table in tables:
            conn.execute(f"DELETE FROM {table}")


def seed_demo(db: Database, settings: Settings, *, reset: bool = False) -> dict[str, int]:
    db.migrate()
    if reset:
        reset_demo(db)
    repo = Repository(db, settings)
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
        "INSERT OR REPLACE INTO source_runs(id,source,mode,status,records,error_summary,started_at,completed_at) VALUES('run-demo-fixtures','fixture-catalog','fixture','success',?,NULL,?,?)",
        (opportunity_count, now, now),
    )
    db.execute(
        "INSERT OR IGNORE INTO saved_searches(id,organization_id,owner_user_id,name,filters_json,created_at) VALUES('search-cloud','org-northstar','user-owner','Cloud and data pursuits',?,?)",
        (json_text({"keyword": "cloud", "kind": "contract"}), now),
    )
    return {"users": len(DEMO_ACCOUNTS), "organizations": len(ORGANIZATIONS), "profiles": profile_count, "opportunities": opportunity_count}
