from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any

from .config import Settings
from .db import Database, json_text, new_id, utc_now
from .models import Evaluation, NormalizedOpportunity, ProfileSnapshot
from .security import new_token, token_hash


def _load(value: str | None, default: Any) -> Any:
    if not value:
        return default
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return default


class Repository:
    def __init__(self, db: Database, settings: Settings):
        self.db = db
        self.settings = settings

    def create_session(self, user_id: str) -> tuple[str, str]:
        raw = new_token()
        csrf = new_token()
        session_id = new_id("ses")
        expires = (datetime.now(timezone.utc) + timedelta(hours=self.settings.session_hours)).isoformat(timespec="seconds")
        self.db.execute(
            "INSERT INTO sessions(id,user_id,token_hash,csrf_token,expires_at,created_at) VALUES(?,?,?,?,?,?)",
            (session_id, user_id, token_hash(raw, self.settings.secret_key), csrf, expires, utc_now()),
        )
        return raw, csrf

    def delete_session(self, raw_token: str) -> None:
        self.db.execute("DELETE FROM sessions WHERE token_hash=?", (token_hash(raw_token, self.settings.secret_key),))

    def user_by_email(self, email: str):
        return self.db.one("SELECT * FROM users WHERE lower(email)=lower(?) AND active=1", (email.strip(),))

    def context_for_session(self, raw_token: str | None) -> dict[str, Any] | None:
        if not raw_token:
            return None
        row = self.db.one(
            """SELECT s.id session_id,s.csrf_token,s.expires_at,u.id user_id,u.email,u.display_name,u.role user_role,
                      m.organization_id,m.role membership_role,o.name organization_name,o.slug organization_slug
               FROM sessions s JOIN users u ON u.id=s.user_id
               LEFT JOIN memberships m ON m.user_id=u.id
               LEFT JOIN organizations o ON o.id=m.organization_id
               WHERE s.token_hash=? AND s.expires_at>? AND u.active=1
               ORDER BY CASE m.role WHEN 'owner' THEN 0 ELSE 1 END LIMIT 1""",
            (token_hash(raw_token, self.settings.secret_key), utc_now()),
        )
        return dict(row) if row else None

    def profile(self, profile_id: str) -> ProfileSnapshot | None:
        row = self.db.one("SELECT * FROM profiles WHERE id=?", (profile_id,))
        return ProfileSnapshot.model_validate(_load(row["public_summary_json"], {})) if row else None

    def organization_profile(self, organization_id: str) -> ProfileSnapshot:
        row = self.db.one(
            "SELECT * FROM profiles WHERE organization_id=? AND profile_type='organization' ORDER BY created_at LIMIT 1",
            (organization_id,),
        )
        if not row:
            raise LookupError("Organization profile not found")
        return ProfileSnapshot.model_validate(_load(row["public_summary_json"], {}))

    def owned_profile(self, context: dict[str, Any]) -> ProfileSnapshot | None:
        if context.get("organization_id"):
            row = self.db.one("SELECT public_summary_json FROM profiles WHERE organization_id=? AND profile_type='organization' ORDER BY created_at LIMIT 1", (context["organization_id"],))
        else:
            row = self.db.one("SELECT public_summary_json FROM profiles WHERE user_id=? AND profile_type='professional' ORDER BY created_at LIMIT 1", (context["user_id"],))
        return ProfileSnapshot.model_validate(_load(row["public_summary_json"], {})) if row else None

    def update_owned_profile(self, context: dict[str, Any], values: dict[str, Any]) -> ProfileSnapshot:
        current = self.owned_profile(context)
        profile_type = "organization" if context.get("organization_id") else "professional"
        if current:
            data = current.model_dump(mode="json")
        else:
            data = {
                "id": new_id("profile"), "profile_type": profile_type,
                "display_name": values.get("display_name") or context["display_name"],
            }
        for field in ["display_name", "description", "location", "availability", "clearance"]:
            if field in values:
                data[field] = str(values[field])[:2000]
        for field in ["capabilities", "technologies", "certifications", "collaboration_preferences", "service_area", "naics", "psc"]:
            if field in values:
                raw = values[field]
                data[field] = [str(item).strip() for item in (raw if isinstance(raw, list) else str(raw).split(",")) if str(item).strip()][:50]
        if "remote_delivery" in values:
            data["remote_delivery"] = bool(values["remote_delivery"])
        profile = ProfileSnapshot.model_validate(data)
        before = current.model_dump(mode="json") if current else None
        now = utc_now()
        self.db.execute(
            """INSERT INTO profiles(id,profile_type,organization_id,user_id,display_name,public_summary_json,private_details_json,searchable,verification_state,created_at,updated_at)
               VALUES(?,?,?,?,?,?,?,1,?,?,?)
               ON CONFLICT(id) DO UPDATE SET display_name=excluded.display_name,public_summary_json=excluded.public_summary_json,updated_at=excluded.updated_at""",
            (profile.id, profile.profile_type, context.get("organization_id"), None if context.get("organization_id") else context["user_id"], profile.display_name, json_text(profile.model_dump(mode="json")), "{}", profile.verification_state, now, now),
        )
        self.db.audit("profile.changed", "profile", profile.id, organization_id=context.get("organization_id"), actor_user_id=context["user_id"], before=before, after=profile.model_dump(mode="json"))
        return profile

    def list_profiles(self, *, exclude_organization_id: str | None = None, keyword: str = "", profile_type: str = "") -> list[ProfileSnapshot]:
        rows = self.db.all("SELECT * FROM profiles WHERE searchable=1 ORDER BY display_name")
        output = []
        for row in rows:
            if exclude_organization_id and row["organization_id"] == exclude_organization_id:
                continue
            profile = ProfileSnapshot.model_validate(_load(row["public_summary_json"], {}))
            if profile_type and profile.profile_type != profile_type:
                continue
            if keyword and keyword.lower() not in json_text(profile.model_dump()).lower():
                continue
            output.append(profile)
        return output

    def opportunity(self, opportunity_id: str) -> NormalizedOpportunity | None:
        row = self.db.one("SELECT normalized_json FROM opportunities WHERE id=?", (opportunity_id,))
        return NormalizedOpportunity.model_validate(_load(row["normalized_json"], {})) if row else None

    def upsert_opportunity(self, opportunity: NormalizedOpportunity) -> None:
        payload = opportunity.model_dump(mode="json")
        content_hash = hashlib.sha256(json_text(payload).encode()).hexdigest()
        now = utc_now()
        self.db.execute(
            """INSERT INTO opportunities(id,source,source_id,kind,title,agency,status,posted_date,close_date,description,source_url,
                   normalized_json,source_specific_json,fixture_backed,content_hash,first_seen_at,last_seen_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(source,source_id) DO UPDATE SET
                   kind=excluded.kind,title=excluded.title,agency=excluded.agency,status=excluded.status,
                   posted_date=excluded.posted_date,close_date=excluded.close_date,description=excluded.description,
                   source_url=excluded.source_url,normalized_json=excluded.normalized_json,
                   source_specific_json=excluded.source_specific_json,fixture_backed=excluded.fixture_backed,
                   content_hash=excluded.content_hash,last_seen_at=excluded.last_seen_at""",
            (
                opportunity.id, opportunity.source, opportunity.source_id, opportunity.kind.value, opportunity.title,
                opportunity.agency, opportunity.status, opportunity.posted_date, opportunity.close_date,
                opportunity.description, opportunity.source_url, json_text(payload), json_text(opportunity.source_specific),
                int(opportunity.fixture_backed), content_hash, now, now,
            ),
        )

    def save_evaluation(self, organization_id: str, evaluation: Evaluation) -> Evaluation:
        self.db.execute(
            """INSERT INTO evaluations(id,organization_id,profile_id,opportunity_id,evaluation_json,recommendation,fit_score,
                   confidence_score,evaluation_version,model_version,input_hash,created_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(organization_id,profile_id,opportunity_id,input_hash) DO UPDATE SET
                   evaluation_json=excluded.evaluation_json,recommendation=excluded.recommendation,
                   fit_score=excluded.fit_score,confidence_score=excluded.confidence_score,model_version=excluded.model_version""",
            (
                evaluation.id, organization_id, evaluation.profile_id, evaluation.opportunity_id,
                json_text(evaluation.model_dump(mode="json")), evaluation.recommendation.value,
                evaluation.fit_score, evaluation.confidence_score, evaluation.evaluation_version,
                evaluation.model_version, evaluation.input_hash, utc_now(),
            ),
        )
        return evaluation

    def latest_evaluation(self, organization_id: str, opportunity_id: str) -> Evaluation | None:
        row = self.db.one(
            "SELECT evaluation_json FROM evaluations WHERE organization_id=? AND opportunity_id=? ORDER BY created_at DESC LIMIT 1",
            (organization_id, opportunity_id),
        )
        return Evaluation.model_validate(_load(row["evaluation_json"], {})) if row else None

    def list_opportunities(self, organization_id: str, **filters) -> list[dict[str, Any]]:
        rows = self.db.all("SELECT * FROM opportunities ORDER BY close_date, posted_date DESC")
        output: list[dict[str, Any]] = []
        for row in rows:
            opportunity = NormalizedOpportunity.model_validate(_load(row["normalized_json"], {}))
            if filters.get("kind") and opportunity.kind.value != filters["kind"]:
                continue
            keyword = str(filters.get("keyword") or "").lower()
            if keyword and keyword not in f"{opportunity.title} {opportunity.description} {opportunity.agency}".lower():
                continue
            if filters.get("agency") and filters["agency"].lower() not in opportunity.agency.lower():
                continue
            if filters.get("naics") and filters["naics"] not in opportunity.naics:
                continue
            if filters.get("psc") and filters["psc"] not in opportunity.psc:
                continue
            evaluation = self.latest_evaluation(organization_id, opportunity.id)
            decision = self.db.one(
                "SELECT action,created_at FROM decisions WHERE organization_id=? AND opportunity_id=? ORDER BY created_at DESC LIMIT 1",
                (organization_id, opportunity.id),
            )
            if filters.get("recommendation") and (not evaluation or evaluation.recommendation.value != filters["recommendation"]):
                continue
            if filters.get("decision") and (not decision or decision["action"] != filters["decision"]):
                continue
            output.append({"opportunity": opportunity, "evaluation": evaluation, "decision": dict(decision) if decision else None})
        return output

    def record_decision(self, context: dict[str, Any], opportunity_id: str, action: str, score: int, evidence_version: str, decision_context: dict[str, Any]) -> str:
        decision_id = new_id("dec")
        self.db.execute(
            "INSERT INTO decisions(id,organization_id,actor_user_id,opportunity_id,action,context_json,score,evidence_version,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (decision_id, context["organization_id"], context["user_id"], opportunity_id, action, json_text(decision_context), score, evidence_version, utc_now()),
        )
        self.db.audit("decision.recorded", "opportunity", opportunity_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"action": action, "score": score}, rule_version=evidence_version)
        return decision_id

    def reset_preferences(self, context: dict[str, Any]) -> None:
        before = self.db.one("SELECT COUNT(*) count FROM decisions WHERE organization_id=?", (context["organization_id"],))["count"]
        self.db.execute("DELETE FROM decisions WHERE organization_id=?", (context["organization_id"],))
        self.db.audit("preferences.reset", "organization", context["organization_id"], organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"decision_count": before}, after={"decision_count": 0})

    def create_connection_request(self, context: dict[str, Any], target_profile_id: str, opportunity_id: str, message: str, requested_role: str, capabilities: list[str]) -> str:
        request_id = new_id("conn")
        self.db.execute(
            """INSERT INTO connection_requests(id,requester_user_id,requester_organization_id,target_profile_id,opportunity_id,message,
                   requested_role,capabilities_sought_json,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (request_id, context["user_id"], context["organization_id"], target_profile_id, opportunity_id or None, message[:1000], requested_role[:120], json_text(capabilities), "pending", utc_now()),
        )
        self.db.audit("connection.requested", "connection_request", request_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"target_profile_id": target_profile_id, "opportunity_id": opportunity_id, "requested_role": requested_role})
        return request_id

    def connection(self, request_id: str):
        return self.db.one("SELECT * FROM connection_requests WHERE id=?", (request_id,))

    def list_connections(self, context: dict[str, Any]) -> list[dict[str, Any]]:
        rows = self.db.all(
            """SELECT c.*,p.display_name target_name,o.title opportunity_title FROM connection_requests c
               JOIN profiles p ON p.id=c.target_profile_id LEFT JOIN opportunities o ON o.id=c.opportunity_id
               WHERE c.requester_organization_id=? OR p.organization_id=? OR p.user_id=? ORDER BY c.created_at DESC""",
            (context["organization_id"], context["organization_id"], context["user_id"]),
        )
        return [dict(row) for row in rows]

    def respond_connection(self, context: dict[str, Any], request_id: str, status: str, *, demo_override: bool = False) -> None:
        row = self.db.one(
            """SELECT c.*,p.organization_id target_org,p.user_id target_user FROM connection_requests c
               JOIN profiles p ON p.id=c.target_profile_id WHERE c.id=?""",
            (request_id,),
        )
        if not row:
            raise LookupError("Connection request not found")
        authorized = row["target_org"] == context["organization_id"] or row["target_user"] == context["user_id"]
        if not authorized and not (demo_override and self.settings.demo_mode and row["requester_organization_id"] == context["organization_id"]):
            raise PermissionError("Only the target collaborator can respond")
        if row["status"] != "pending":
            return
        self.db.execute(
            "UPDATE connection_requests SET status=?,responded_by_user_id=?,responded_at=? WHERE id=?",
            (status, context["user_id"], utc_now(), request_id),
        )
        self.db.audit("connection.responded", "connection_request", request_id, organization_id=row["requester_organization_id"], actor_user_id=context["user_id"], before={"status": "pending"}, after={"status": status}, source="demo" if demo_override else "web")

    def create_team(self, context: dict[str, Any], opportunity_id: str, name: str, member_profile_ids: list[str]) -> str:
        team_id = new_id("team")
        primary = self.organization_profile(context["organization_id"])
        with self.db.connect() as conn:
            conn.execute("INSERT INTO teams(id,organization_id,opportunity_id,name,owner_user_id,status,created_at) VALUES(?,?,?,?,?,'forming',?)", (team_id, context["organization_id"], opportunity_id, name[:180], context["user_id"], utc_now()))
            all_ids = list(dict.fromkeys([primary.id, *member_profile_ids]))
            for profile_id in all_ids:
                profile = self.profile(profile_id)
                if profile:
                    conn.execute("INSERT INTO team_members(team_id,profile_id,role,capabilities_json,joined_at) VALUES(?,?,?,?,?)", (team_id, profile_id, "Lead" if profile_id == primary.id else "Specialist partner", json_text(profile.capabilities), utc_now()))
        self.db.audit("team.created", "team", team_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"opportunity_id": opportunity_id, "members": member_profile_ids})
        return team_id

    def team(self, context: dict[str, Any], team_id: str) -> dict[str, Any] | None:
        row = self.db.one("SELECT * FROM teams WHERE id=? AND organization_id=?", (team_id, context["organization_id"]))
        if not row:
            return None
        members = self.db.all("SELECT tm.*,p.public_summary_json,p.display_name FROM team_members tm JOIN profiles p ON p.id=tm.profile_id WHERE tm.team_id=?", (team_id,))
        return {**dict(row), "members": [{**dict(member), "profile": _load(member["public_summary_json"], {})} for member in members]}

    def create_or_get_pursuit(self, context: dict[str, Any], opportunity_id: str, team_id: str | None, evaluation_id: str | None, remaining_gaps: list[str]) -> str:
        existing = self.db.one("SELECT id FROM pursuits WHERE organization_id=? AND opportunity_id=?", (context["organization_id"], opportunity_id))
        if existing:
            if team_id:
                self.db.execute("UPDATE pursuits SET team_id=?,remaining_gaps_json=?,updated_at=? WHERE id=?", (team_id, json_text(remaining_gaps), utc_now(), existing["id"]))
            return str(existing["id"])
        opportunity = self.opportunity(opportunity_id)
        if not opportunity:
            raise LookupError("Opportunity not found")
        pursuit_id = new_id("pur")
        now = utc_now()
        self.db.execute(
            """INSERT INTO pursuits(id,organization_id,opportunity_id,team_id,owner_user_id,title,status,current_evaluation_id,remaining_gaps_json,created_at,updated_at)
               VALUES(?,?,?,?,?,?,'undecided',?,?,?,?)""",
            (pursuit_id, context["organization_id"], opportunity_id, team_id, context["user_id"], opportunity.title, evaluation_id, json_text(remaining_gaps), now, now),
        )
        for title in ["Confirm official notice and amendments", "Resolve mandatory capability gaps", "Draft human go/no-go brief", "Assign compliance review"]:
            self.db.execute("INSERT INTO pursuit_tasks(id,pursuit_id,title,completed,created_at) VALUES(?,?,?,0,?)", (new_id("task"), pursuit_id, title, now))
        self.db.audit("pursuit.created", "pursuit", pursuit_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"opportunity_id": opportunity_id, "team_id": team_id})
        return pursuit_id

    def pursuit(self, context: dict[str, Any], pursuit_id: str) -> dict[str, Any] | None:
        row = self.db.one(
            """SELECT p.*,o.normalized_json,e.evaluation_json FROM pursuits p JOIN opportunities o ON o.id=p.opportunity_id
               LEFT JOIN evaluations e ON e.id=p.current_evaluation_id WHERE p.id=? AND p.organization_id=?""",
            (pursuit_id, context["organization_id"]),
        )
        if not row:
            return None
        tasks = [dict(item) for item in self.db.all("SELECT * FROM pursuit_tasks WHERE pursuit_id=? ORDER BY created_at", (pursuit_id,))]
        notes = [dict(item) for item in self.db.all("SELECT n.*,u.display_name author_name FROM pursuit_notes n JOIN users u ON u.id=n.author_user_id WHERE pursuit_id=? ORDER BY n.created_at DESC", (pursuit_id,))]
        audit = [dict(item) for item in self.db.all("SELECT * FROM audit_events WHERE organization_id=? AND (object_id=? OR object_id=?) ORDER BY created_at DESC LIMIT 30", (context["organization_id"], pursuit_id, row["opportunity_id"]))]
        return {**dict(row), "opportunity": _load(row["normalized_json"], {}), "evaluation": _load(row["evaluation_json"], {}), "remaining_gaps": _load(row["remaining_gaps_json"], []), "tasks": tasks, "notes": notes, "audit": audit}

    def list_pursuits(self, context: dict[str, Any]) -> list[dict[str, Any]]:
        return [dict(row) for row in self.db.all("SELECT * FROM pursuits WHERE organization_id=? ORDER BY updated_at DESC", (context["organization_id"],))]

    def update_pursuit_status(self, context: dict[str, Any], pursuit_id: str, status: str) -> None:
        allowed = {"undecided", "gathering information", "teaming", "go", "no-go", "submitted", "withdrawn", "awarded", "lost"}
        if status not in allowed:
            raise ValueError("Invalid pursuit status")
        row = self.db.one("SELECT status FROM pursuits WHERE id=? AND organization_id=?", (pursuit_id, context["organization_id"]))
        if not row:
            raise PermissionError("Pursuit is outside this organization")
        self.db.execute("UPDATE pursuits SET status=?,updated_at=? WHERE id=?", (status, utc_now(), pursuit_id))
        self.db.audit("pursuit.status_changed", "pursuit", pursuit_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"status": row["status"]}, after={"status": status})

    def toggle_task(self, context: dict[str, Any], pursuit_id: str, task_id: str) -> None:
        row = self.db.one("SELECT t.completed FROM pursuit_tasks t JOIN pursuits p ON p.id=t.pursuit_id WHERE t.id=? AND p.id=? AND p.organization_id=?", (task_id, pursuit_id, context["organization_id"]))
        if not row:
            raise PermissionError("Task is outside this organization")
        completed = 0 if row["completed"] else 1
        self.db.execute("UPDATE pursuit_tasks SET completed=? WHERE id=?", (completed, task_id))
        self.db.audit("pursuit.task_updated", "pursuit_task", task_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"completed": bool(row["completed"])}, after={"completed": bool(completed)})

    def add_note(self, context: dict[str, Any], pursuit_id: str, body: str) -> None:
        owned = self.db.one("SELECT id FROM pursuits WHERE id=? AND organization_id=?", (pursuit_id, context["organization_id"]))
        if not owned:
            raise PermissionError("Pursuit is outside this organization")
        note_id = new_id("note")
        self.db.execute("INSERT INTO pursuit_notes(id,pursuit_id,author_user_id,body,created_at) VALUES(?,?,?,?,?)", (note_id, pursuit_id, context["user_id"], body[:4000], utc_now()))
        self.db.audit("pursuit.note_added", "pursuit", pursuit_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"note_id": note_id})
