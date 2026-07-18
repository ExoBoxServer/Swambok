from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any

from .config import Settings
from .db import Database, json_text, new_id, utc_now
from .intelligence import CapabilityStatementExtractor, RequirementIntelligence
from .matching import MATCHING_RULE_VERSION, ONTOLOGY_VERSION
from .models import CollaboratorMatch, Evaluation, NormalizedOpportunity, ProfileSnapshot
from .ontology import CapabilityOntology, normalize_capability_text
from .security import new_token, token_hash
from .taxonomy import FAMILIES, lane_for_family
from .workflows import PURSUIT_TRANSITIONS, REQUIREMENT_STATES, SBA_TRANSITIONS, require_transition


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
        self.ontology = CapabilityOntology.from_path(settings.fixture_dir / "capability_ontology.json")
        self.requirement_intelligence = RequirementIntelligence(self.ontology)

    @staticmethod
    def _load_public(value: str | None) -> Any:
        return _load(value, {})

    def create_session(self, user_id: str) -> tuple[str, str]:
        raw = new_token()
        csrf = new_token()
        session_id = new_id("ses")
        expires = (datetime.now(timezone.utc) + timedelta(hours=self.settings.session_hours)).isoformat(timespec="seconds")
        membership = self.db.one(
            "SELECT organization_id FROM memberships WHERE user_id=? ORDER BY CASE role WHEN 'owner' THEN 0 ELSE 1 END,organization_id LIMIT 1",
            (user_id,),
        )
        self.db.execute(
            "INSERT INTO sessions(id,user_id,token_hash,csrf_token,expires_at,created_at,active_organization_id) VALUES(?,?,?,?,?,?,?)",
            (session_id, user_id, token_hash(raw, self.settings.secret_key), csrf, expires, utc_now(), membership["organization_id"] if membership else None),
        )
        return raw, csrf

    def delete_session(self, raw_token: str) -> None:
        self.db.execute("DELETE FROM sessions WHERE token_hash=?", (token_hash(raw_token, self.settings.secret_key),))

    def user_by_email(self, email: str):
        return self.db.one("SELECT * FROM users WHERE lower(email)=lower(?) AND active=1", (email.strip(),))

    def login_allowed(self, email: str, *, limit: int = 5, window_minutes: int = 15) -> bool:
        identity = token_hash(email.strip().lower(), self.settings.secret_key)
        cutoff = (datetime.now(timezone.utc) - timedelta(minutes=window_minutes)).isoformat(timespec="seconds")
        row = self.db.one("SELECT COUNT(*) count FROM login_attempts WHERE identity_hash=? AND successful=0 AND attempted_at>=?", (identity, cutoff))
        return not row or row["count"] < limit

    def record_login_attempt(self, email: str, successful: bool) -> None:
        identity = token_hash(email.strip().lower(), self.settings.secret_key)
        self.db.execute("INSERT INTO login_attempts(id,identity_hash,successful,attempted_at) VALUES(?,?,?,?)", (new_id("login"), identity, int(successful), utc_now()))
        if successful:
            self.db.execute("DELETE FROM login_attempts WHERE identity_hash=? AND successful=0", (identity,))

    def context_for_session(self, raw_token: str | None) -> dict[str, Any] | None:
        if not raw_token:
            return None
        row = self.db.one(
            """SELECT s.id session_id,s.csrf_token,s.expires_at,u.id user_id,u.email,u.display_name,u.role user_role,
                      m.organization_id,m.role membership_role,o.name organization_name,o.slug organization_slug,s.active_lane
               FROM sessions s JOIN users u ON u.id=s.user_id
               LEFT JOIN memberships m ON m.user_id=u.id AND m.organization_id=COALESCE(s.active_organization_id,m.organization_id)
               LEFT JOIN organizations o ON o.id=m.organization_id
               WHERE s.token_hash=? AND s.expires_at>? AND u.active=1
               ORDER BY CASE m.role WHEN 'owner' THEN 0 ELSE 1 END LIMIT 1""",
            (token_hash(raw_token, self.settings.secret_key), utc_now()),
        )
        return dict(row) if row else None

    def organizations_for_user(self, user_id: str) -> list[dict[str, Any]]:
        return [dict(row) for row in self.db.all(
            """SELECT o.id,o.name,o.slug,m.role FROM memberships m JOIN organizations o ON o.id=m.organization_id
               WHERE m.user_id=? ORDER BY o.name""",
            (user_id,),
        )]

    def set_active_organization(self, context: dict[str, Any], organization_id: str) -> None:
        membership = self.db.one(
            "SELECT role FROM memberships WHERE user_id=? AND organization_id=?",
            (context["user_id"], organization_id),
        )
        if not membership:
            raise PermissionError("Organization membership is required")
        lane = self.db.one(
            "SELECT lane FROM organization_lanes WHERE organization_id=? AND active=1 ORDER BY CASE lane WHEN 'PROCUREMENT' THEN 0 WHEN 'GRANT' THEN 1 WHEN 'SBA_PROGRAM' THEN 2 ELSE 3 END LIMIT 1",
            (organization_id,),
        )
        self.db.execute(
            "UPDATE sessions SET active_organization_id=?,active_lane=? WHERE id=? AND user_id=?",
            (organization_id, lane["lane"] if lane else "PROCUREMENT", context["session_id"], context["user_id"]),
        )
        self.db.audit(
            "session.organization_selected", "organization", organization_id,
            organization_id=organization_id, actor_user_id=context["user_id"],
            before={"organization_id": context.get("organization_id")}, after={"organization_id": organization_id},
        )

    def organization_lanes(self, organization_id: str) -> list[dict[str, Any]]:
        return [dict(row) for row in self.db.all(
            "SELECT * FROM organization_lanes WHERE organization_id=? AND active=1 ORDER BY CASE lane WHEN 'PROCUREMENT' THEN 0 WHEN 'GRANT' THEN 1 WHEN 'SBA_PROGRAM' THEN 2 ELSE 3 END",
            (organization_id,),
        )]

    def activate_lane(self, context: dict[str, Any], lane: str, *, active: bool = True) -> None:
        lane = lane.upper()
        if lane not in FAMILIES:
            raise ValueError("Unknown opportunity lane")
        now = utc_now()
        self.db.execute(
            """INSERT INTO organization_lanes(organization_id,lane,active,settings_json,activated_by_user_id,activated_at,updated_at)
               VALUES(?,?,?,'{}',?,?,?) ON CONFLICT(organization_id,lane) DO UPDATE SET active=excluded.active,updated_at=excluded.updated_at""",
            (context["organization_id"], lane, int(active), context["user_id"], now, now),
        )
        self.db.audit("lane.activated" if active else "lane.deactivated", "organization_lane", lane,
                      organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"active": active})

    def set_active_lane(self, context: dict[str, Any], lane: str) -> None:
        lane = lane.upper()
        active = {item["lane"] for item in self.organization_lanes(context["organization_id"])}
        if lane not in active:
            raise ValueError("Activate this opportunity lane before selecting it")
        self.db.execute("UPDATE sessions SET active_lane=? WHERE id=?", (lane, context["session_id"]))

    def lane_extensions(self, profile_id: str, *, include_private: bool = False) -> dict[str, dict[str, Any]]:
        output: dict[str, dict[str, Any]] = {}
        for row in self.db.all("SELECT * FROM profile_lane_extensions WHERE profile_id=?", (profile_id,)):
            details = _load(row["public_details_json"], {})
            if include_private:
                details["private"] = _load(row["private_details_json"], {})
            details["completeness"] = row["completeness"]
            output[row["lane"]] = details
        return output

    def update_lane_extension(self, context: dict[str, Any], lane: str, public_details: dict[str, Any], private_details: dict[str, Any]) -> None:
        profile = self.owned_profile(context)
        if not profile:
            raise LookupError("Profile not found")
        lane = lane.upper()
        if lane not in {item["lane"] for item in self.organization_lanes(context["organization_id"])}:
            raise ValueError("Lane extension requires an active organization lane")
        populated = sum(value not in (None, "", [], {}) for value in public_details.values())
        completeness = min(100, populated * 12)
        now = utc_now()
        self.db.execute(
            """INSERT INTO profile_lane_extensions(profile_id,lane,public_details_json,private_details_json,completeness,updated_by_user_id,updated_at)
               VALUES(?,?,?,?,?,?,?) ON CONFLICT(profile_id,lane) DO UPDATE SET public_details_json=excluded.public_details_json,
               private_details_json=excluded.private_details_json,completeness=excluded.completeness,updated_by_user_id=excluded.updated_by_user_id,updated_at=excluded.updated_at""",
            (profile.id, lane, json_text(public_details), json_text(private_details), completeness, context["user_id"], now),
        )
        self.db.audit("profile.lane.updated", "profile", profile.id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"lane": lane, "completeness": completeness})

    def profile(self, profile_id: str) -> ProfileSnapshot | None:
        row = self.db.one("SELECT * FROM profiles WHERE id=?", (profile_id,))
        if not row:
            return None
        profile = ProfileSnapshot.model_validate(_load(row["public_summary_json"], {}))
        if row["organization_id"]:
            profile.active_lanes = [item["lane"] for item in self.organization_lanes(row["organization_id"])]
        profile.lane_extensions = self.lane_extensions(profile.id)
        return profile

    def organization_profile(self, organization_id: str) -> ProfileSnapshot:
        row = self.db.one(
            "SELECT * FROM profiles WHERE organization_id=? AND profile_type='organization' ORDER BY created_at LIMIT 1",
            (organization_id,),
        )
        if not row:
            raise LookupError("Organization profile not found")
        profile = ProfileSnapshot.model_validate(_load(row["public_summary_json"], {}))
        profile.active_lanes = [item["lane"] for item in self.organization_lanes(organization_id)]
        profile.lane_extensions = self.lane_extensions(profile.id)
        return profile

    def owned_profile(self, context: dict[str, Any]) -> ProfileSnapshot | None:
        if context.get("organization_id"):
            row = self.db.one("SELECT public_summary_json FROM profiles WHERE organization_id=? AND profile_type='organization' ORDER BY created_at LIMIT 1", (context["organization_id"],))
        else:
            row = self.db.one("SELECT public_summary_json FROM profiles WHERE user_id=? AND profile_type='professional' ORDER BY created_at LIMIT 1", (context["user_id"],))
        if not row:
            return None
        profile = ProfileSnapshot.model_validate(_load(row["public_summary_json"], {}))
        if context.get("organization_id"):
            profile.active_lanes = [item["lane"] for item in self.organization_lanes(context["organization_id"])]
        profile.lane_extensions = self.lane_extensions(profile.id, include_private=True)
        return profile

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
        for field in ["display_name", "description", "location", "availability", "clearance", "legal_name", "website", "employee_range", "revenue_range", "uei", "cage_code", "available_capacity"]:
            if field in values:
                data[field] = str(values[field])[:2000]
        for field in ["capabilities", "technologies", "certifications", "collaboration_preferences", "service_area", "naics", "psc", "socioeconomic_designations", "insurance", "preferred_opportunity_types", "geographic_preferences", "business_development_goals", "cloud_platforms", "engagement_preferences", "portfolio_links"]:
            if field in values:
                raw = values[field]
                data[field] = [str(item).strip() for item in (raw if isinstance(raw, list) else str(raw).split(",")) if str(item).strip()][:50]
        if "remote_delivery" in values:
            data["remote_delivery"] = bool(values["remote_delivery"])
        for field in ["organization_size", "preferred_contract_min", "preferred_contract_max", "bonding_capacity"]:
            if field in values and values[field] not in {None, ""}:
                data[field] = int(values[field])
        if "sam_registered" in values:
            data["sam_registered"] = values["sam_registered"] if isinstance(values["sam_registered"], bool) else str(values["sam_registered"]).lower() in {"true", "yes", "1", "registered"}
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
        self.sync_profile_capabilities(profile, fact_status="user-entered")
        return profile

    def profile_visibility(self, context: dict[str, Any]) -> dict[str, str]:
        profile = self.owned_profile(context)
        if not profile:
            return {}
        rows = self.db.all(
            "SELECT field_name,visibility FROM profile_field_visibility WHERE profile_id=? ORDER BY field_name",
            (profile.id,),
        )
        return {row["field_name"]: row["visibility"] for row in rows}

    def update_profile_visibility(self, context: dict[str, Any], field_name: str, visibility: str) -> None:
        profile = self.owned_profile(context)
        if not profile:
            raise LookupError("Profile not found")
        allowed_visibility = {"public", "connected", "pursuit-team", "organization-only", "private"}
        allowed_fields = set(ProfileSnapshot.model_fields) - {"id", "profile_type", "fact_status"}
        if field_name not in allowed_fields or visibility not in allowed_visibility:
            raise ValueError("Unsupported profile visibility setting")
        before = self.db.one(
            "SELECT visibility FROM profile_field_visibility WHERE profile_id=? AND field_name=?",
            (profile.id, field_name),
        )
        self.db.execute(
            """INSERT INTO profile_field_visibility(profile_id,field_name,visibility,updated_at) VALUES(?,?,?,?)
               ON CONFLICT(profile_id,field_name) DO UPDATE SET visibility=excluded.visibility,updated_at=excluded.updated_at""",
            (profile.id, field_name, visibility, utc_now()),
        )
        self.db.audit(
            "profile.visibility_changed", "profile", profile.id,
            organization_id=context.get("organization_id"), actor_user_id=context["user_id"],
            before={field_name: before["visibility"] if before else None}, after={field_name: visibility},
        )

    def sync_profile_capabilities(self, profile: ProfileSnapshot, *, fact_status: str) -> None:
        now = utc_now()
        for original in [*profile.capabilities, *profile.technologies, *profile.certifications, *profile.cloud_platforms]:
            concept = self.ontology.resolve(original)
            if not concept:
                continue
            capability_id = "pcap_" + hashlib.sha256(f"{profile.id}|{concept.id}|{original}".encode()).hexdigest()[:16]
            self.db.execute(
                """INSERT INTO profile_capabilities(id,profile_id,capability_id,original_text,proficiency,fact_status,verification_state,source,evidence_json,created_at,updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(profile_id,capability_id,original_text) DO UPDATE SET
                   fact_status=excluded.fact_status,verification_state=excluded.verification_state,updated_at=excluded.updated_at""",
                (capability_id, profile.id, concept.id, original, "working", fact_status, profile.verification_state, "profile", "[]", now, now),
            )

    def extract_profile_candidates(self, context: dict[str, Any], text: str, source: str = "pasted capability statement") -> dict[str, Any]:
        profile = self.owned_profile(context)
        if not profile:
            raise LookupError("Create a profile before extracting capability facts")
        candidates, warnings = CapabilityStatementExtractor(self.ontology).extract(text, source=source)
        for candidate in candidates:
            candidate_id = new_id("fact")
            self.db.execute(
                "INSERT INTO profile_fact_candidates(id,profile_id,field_name,original_text,normalized_value_json,fact_status,confidence,source,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
                (candidate_id, profile.id, candidate.field_name, candidate.original_text, json_text(candidate.normalized_value), candidate.fact_status, candidate.confidence, candidate.source, utc_now()),
            )
        self.db.audit("profile.candidates_extracted", "profile", profile.id, organization_id=context.get("organization_id"), actor_user_id=context["user_id"], after={"candidate_count": len(candidates), "warnings": warnings}, source="document-intelligence", rule_version="capability-statement-1.0")
        return {"candidates": candidates, "warnings": warnings}

    def profile_fact_candidates(self, context: dict[str, Any]) -> list[dict[str, Any]]:
        profile = self.owned_profile(context)
        if not profile:
            return []
        return [{**dict(row), "normalized_value": _load(row["normalized_value_json"], "")} for row in self.db.all("SELECT * FROM profile_fact_candidates WHERE profile_id=? ORDER BY created_at DESC", (profile.id,))]

    def confirm_profile_candidate(self, context: dict[str, Any], candidate_id: str) -> ProfileSnapshot:
        profile = self.owned_profile(context)
        if not profile:
            raise PermissionError("Profile not found")
        row = self.db.one("SELECT * FROM profile_fact_candidates WHERE id=? AND profile_id=?", (candidate_id, profile.id))
        if not row:
            raise PermissionError("Candidate is outside this profile")
        data = profile.model_dump(mode="json")
        field = row["field_name"]
        if field not in data or not isinstance(data[field], list):
            raise ValueError("Candidate field cannot be confirmed")
        value = _load(row["normalized_value_json"], "")
        data[field] = list(dict.fromkeys([*data[field], str(value)]))
        data.setdefault("fact_status", {})[field] = "user-confirmed"
        updated = ProfileSnapshot.model_validate(data)
        self.db.execute("UPDATE profiles SET public_summary_json=?,updated_at=? WHERE id=?", (json_text(updated.model_dump(mode="json")), utc_now(), profile.id))
        self.db.execute("UPDATE profile_fact_candidates SET fact_status='user-confirmed',confirmed_by_user_id=?,confirmed_at=? WHERE id=?", (context["user_id"], utc_now(), candidate_id))
        self.sync_profile_capabilities(updated, fact_status="user-confirmed")
        self.db.audit("profile.candidate_confirmed", "profile_fact_candidate", candidate_id, organization_id=context.get("organization_id"), actor_user_id=context["user_id"], after={"field": field, "value": value})
        return updated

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

    def upsert_opportunity(self, opportunity: NormalizedOpportunity) -> str:
        payload = opportunity.model_dump(mode="json")
        content_hash = hashlib.sha256(json_text(payload).encode()).hexdigest()
        now = utc_now()
        existing = self.db.one("SELECT content_hash,normalized_json FROM opportunities WHERE source=? AND source_id=?", (opportunity.source, opportunity.source_id))
        outcome = "accepted"
        if existing and existing["content_hash"] == content_hash:
            outcome = "duplicate"
        elif existing:
            old_payload = _load(existing["normalized_json"], {})
            changed_fields = sorted(key for key in set(old_payload) | set(payload) if old_payload.get(key) != payload.get(key))
            sequence_row = self.db.one("SELECT COALESCE(MAX(sequence),0)+1 sequence FROM opportunity_amendments WHERE opportunity_id=?", (opportunity.id,))
            sequence = sequence_row["sequence"] if sequence_row else 1
            deadline_changed = "close_date" in changed_fields
            requirements_changed = bool({"explicit_requirements", "inferred_requirements", "mandatory_certifications", "required_clearance", "eligibility", "set_aside"} & set(changed_fields))
            amendment_id = new_id("amd")
            summary = "Changed: " + ", ".join(changed_fields)
            self.db.execute(
                """INSERT INTO opportunity_amendments(id,opportunity_id,sequence,source_updated_at,changed_fields_json,previous_hash,current_hash,summary,deadline_changed,requirements_changed,requires_human_review,created_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,1,?)""",
                (amendment_id, opportunity.id, sequence, payload.get("source_specific", {}).get("last_modified"), json_text(changed_fields), existing["content_hash"], content_hash, summary, int(deadline_changed), int(requirements_changed), now),
            )
            self.db.execute("UPDATE evaluations SET stale=1 WHERE opportunity_id=?", (opportunity.id,))
            outcome = "amended"
        self.db.execute(
            """INSERT INTO opportunities(id,source,source_id,kind,title,agency,status,posted_date,close_date,description,source_url,
                   normalized_json,source_specific_json,fixture_backed,content_hash,first_seen_at,last_seen_at,family,subtype,classification_version)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(source,source_id) DO UPDATE SET
                   kind=excluded.kind,title=excluded.title,agency=excluded.agency,status=excluded.status,
                   posted_date=excluded.posted_date,close_date=excluded.close_date,description=excluded.description,
                   source_url=excluded.source_url,normalized_json=excluded.normalized_json,
                   source_specific_json=excluded.source_specific_json,fixture_backed=excluded.fixture_backed,
                   content_hash=excluded.content_hash,last_seen_at=excluded.last_seen_at,family=excluded.family,
                   subtype=excluded.subtype,classification_version=excluded.classification_version""",
            (
                opportunity.id, opportunity.source, opportunity.source_id, opportunity.kind.value, opportunity.title,
                opportunity.agency, opportunity.status, opportunity.posted_date, opportunity.close_date,
                opportunity.description, opportunity.source_url, json_text(payload), json_text(opportunity.source_specific),
                int(opportunity.fixture_backed), content_hash, now, now, opportunity.family.value,
                opportunity.subtype, opportunity.classification_version,
            ),
        )
        raw_hash = hashlib.sha256(json_text(opportunity.source_specific).encode()).hexdigest()
        raw_id = "raw_" + hashlib.sha256(f"{opportunity.id}|{raw_hash}".encode()).hexdigest()[:16]
        self.db.execute(
            "INSERT OR IGNORE INTO opportunity_raw_payloads(id,opportunity_id,source,content_hash,payload_json,received_at,fixture_backed) VALUES(?,?,?,?,?,?,?)",
            (raw_id, opportunity.id, opportunity.source, raw_hash, json_text(opportunity.source_specific), now, int(opportunity.fixture_backed)),
        )
        self.sync_opportunity_requirements(opportunity)
        return outcome

    def sync_opportunity_requirements(self, opportunity: NormalizedOpportunity) -> list[dict[str, Any]]:
        sequence_row = self.db.one("SELECT COALESCE(MAX(sequence),0)+1 version FROM opportunity_amendments WHERE opportunity_id=?", (opportunity.id,))
        version = sequence_row["version"] if sequence_row else 1
        requirements = self.requirement_intelligence.extract(opportunity, version=version)
        self.db.execute("UPDATE opportunity_requirements SET active=0 WHERE opportunity_id=?", (opportunity.id,))
        now = utc_now()
        for requirement in requirements:
            self.db.execute(
                """INSERT INTO opportunity_requirements(id,opportunity_id,capability_id,requirement_type,requirement_text,normalized_name,mandatory,source_location,source_document_id,confidence,extraction_method,confirmation_state,source_passage,version,active,created_at,updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,1,?,?) ON CONFLICT(opportunity_id,normalized_name,source_location,version) DO UPDATE SET
                   active=1,requirement_text=excluded.requirement_text,source_passage=excluded.source_passage,updated_at=excluded.updated_at""",
                (requirement.id, requirement.opportunity_id, requirement.capability_id, requirement.requirement_type, requirement.requirement_text, requirement.normalized_name, int(requirement.mandatory), requirement.source_location, requirement.source_document_id, requirement.confidence, requirement.extraction_method, requirement.confirmation_state, requirement.source_passage, requirement.version, now, now),
            )
        return self.requirements(opportunity.id)

    def requirements(self, opportunity_id: str, *, active_only: bool = True) -> list[dict[str, Any]]:
        sql = "SELECT * FROM opportunity_requirements WHERE opportunity_id=?"
        if active_only:
            sql += " AND active=1"
        sql += " ORDER BY mandatory DESC, requirement_type, normalized_name"
        return [dict(row) for row in self.db.all(sql, (opportunity_id,))]

    def amendments(self, opportunity_id: str) -> list[dict[str, Any]]:
        return [{**dict(row), "changed_fields": _load(row["changed_fields_json"], [])} for row in self.db.all("SELECT * FROM opportunity_amendments WHERE opportunity_id=? ORDER BY sequence DESC", (opportunity_id,))]

    def source_health(self) -> list[dict[str, Any]]:
        rows = self.db.all("SELECT * FROM source_runs ORDER BY started_at DESC")
        latest: dict[str, dict[str, Any]] = {}
        for row in rows:
            item = dict(row)
            item["last_attempted_sync"] = item["started_at"]
            item["last_successful_sync"] = item["completed_at"] if item["status"] == "success" else None
            latest.setdefault(item["source"], item)
            if not latest[item["source"]].get("last_successful_sync") and item["status"] == "success":
                latest[item["source"]]["last_successful_sync"] = item["completed_at"]
        return list(latest.values())

    def create_notification(self, organization_id: str, event_type: str, title: str, body: str, object_type: str, object_id: str, *, user_id: str | None = None, fixture_backed: bool = False) -> str:
        notification_id = new_id("not")
        self.db.execute(
            "INSERT INTO notifications(id,organization_id,user_id,event_type,title,body,object_type,object_id,fixture_backed,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (notification_id, organization_id, user_id, event_type, title[:240], body[:2000], object_type, object_id, int(fixture_backed), utc_now()),
        )
        return notification_id

    def notifications(self, context: dict[str, Any], *, unread_only: bool = False) -> list[dict[str, Any]]:
        sql = "SELECT * FROM notifications WHERE organization_id=? AND (user_id IS NULL OR user_id=?)"
        if unread_only:
            sql += " AND read_at IS NULL"
        sql += " ORDER BY created_at DESC LIMIT 100"
        return [dict(row) for row in self.db.all(sql, (context["organization_id"], context["user_id"]))]

    def mark_notification_read(self, context: dict[str, Any], notification_id: str) -> None:
        row = self.db.one("SELECT id FROM notifications WHERE id=? AND organization_id=? AND (user_id IS NULL OR user_id=?)", (notification_id, context["organization_id"], context["user_id"]))
        if not row:
            raise PermissionError("Notification is outside this organization")
        self.db.execute("UPDATE notifications SET read_at=? WHERE id=?", (utc_now(), notification_id))

    def save_evaluation(self, organization_id: str, evaluation: Evaluation) -> Evaluation:
        self.db.execute(
            """INSERT INTO evaluations(id,organization_id,profile_id,opportunity_id,evaluation_json,recommendation,fit_score,
                   confidence_score,evaluation_version,model_version,input_hash,created_at,readiness_score,eligibility_state,stale)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(organization_id,profile_id,opportunity_id,input_hash) DO UPDATE SET
                   evaluation_json=excluded.evaluation_json,recommendation=excluded.recommendation,
                   fit_score=excluded.fit_score,confidence_score=excluded.confidence_score,model_version=excluded.model_version,
                   readiness_score=excluded.readiness_score,eligibility_state=excluded.eligibility_state,stale=0""",
            (
                evaluation.id, organization_id, evaluation.profile_id, evaluation.opportunity_id,
                json_text(evaluation.model_dump(mode="json")), evaluation.recommendation.value,
                evaluation.fit_score, evaluation.confidence_score, evaluation.evaluation_version,
                evaluation.model_version, evaluation.input_hash, utc_now(), evaluation.readiness_score, evaluation.eligibility_state, int(evaluation.stale),
            ),
        )
        return evaluation

    def latest_evaluation(self, organization_id: str, opportunity_id: str) -> Evaluation | None:
        row = self.db.one(
            "SELECT evaluation_json,stale FROM evaluations WHERE organization_id=? AND opportunity_id=? ORDER BY created_at DESC LIMIT 1",
            (organization_id, opportunity_id),
        )
        if not row:
            return None
        evaluation = Evaluation.model_validate(_load(row["evaluation_json"], {}))
        evaluation.stale = bool(row["stale"])
        return evaluation

    def list_opportunities(self, organization_id: str, **filters) -> list[dict[str, Any]]:
        rows = self.db.all("SELECT * FROM opportunities ORDER BY close_date, posted_date DESC")
        output: list[dict[str, Any]] = []
        for row in rows:
            opportunity = NormalizedOpportunity.model_validate(_load(row["normalized_json"], {}))
            if filters.get("kind") and opportunity.kind.value != filters["kind"]:
                continue
            if filters.get("family") and opportunity.family.value != str(filters["family"]).upper():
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

    def save_match_records(self, organization_id: str, opportunity: NormalizedOpportunity, primary: ProfileSnapshot, matches: list[CollaboratorMatch]) -> None:
        for match in matches:
            match_id = "match_" + hashlib.sha256(f"{organization_id}|{opportunity.id}|{match.profile_id}|{match.input_hash}".encode()).hexdigest()[:16]
            self.db.execute(
                """INSERT INTO match_records(id,organization_id,opportunity_id,primary_profile_id,candidate_profile_id,recommendation,
                   fit_score,confidence_score,readiness_score,match_json,matching_rule_version,ontology_version,evaluation_version,
                   model_version,source_data_version,input_hash,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(organization_id,opportunity_id,primary_profile_id,candidate_profile_id,input_hash) DO UPDATE SET
                   match_json=excluded.match_json,recommendation=excluded.recommendation,fit_score=excluded.fit_score,
                   confidence_score=excluded.confidence_score,readiness_score=excluded.readiness_score,created_at=excluded.created_at""",
                (match_id, organization_id, opportunity.id, primary.id, match.profile_id, match.recommendation,
                 match.compatibility_score, match.confidence_score, match.readiness_score, json_text(match.model_dump(mode="json")),
                 MATCHING_RULE_VERSION, ONTOLOGY_VERSION, match.evaluation_version, match.model_version,
                 match.source_data_version, match.input_hash, utc_now()),
            )

    def match_record_id(self, organization_id: str, opportunity_id: str, primary_profile_id: str, candidate_profile_id: str, input_hash: str) -> str | None:
        row = self.db.one(
            """SELECT id FROM match_records WHERE organization_id=? AND opportunity_id=? AND primary_profile_id=?
               AND candidate_profile_id=? AND input_hash=? ORDER BY created_at DESC LIMIT 1""",
            (organization_id, opportunity_id, primary_profile_id, candidate_profile_id, input_hash),
        )
        return str(row["id"]) if row else None

    def record_match_feedback(self, context: dict[str, Any], match_record_id: str, feedback_type: str, reason: str, proposed_fact: dict[str, Any]) -> str:
        row = self.db.one("SELECT id FROM match_records WHERE id=? AND organization_id=?", (match_record_id, context["organization_id"]))
        if not row:
            raise PermissionError("Match record is outside this organization")
        feedback_id = new_id("feedback")
        self.db.execute("INSERT INTO match_feedback(id,match_record_id,actor_user_id,feedback_type,reason,proposed_fact_json,created_at) VALUES(?,?,?,?,?,?,?)",
                        (feedback_id, match_record_id, context["user_id"], feedback_type, reason[:1000], json_text(proposed_fact), utc_now()))
        self.db.audit("match.feedback.recorded", "match_record", match_record_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"feedback_type": feedback_type})
        return feedback_id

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
        self.db.execute("DELETE FROM preference_profiles WHERE organization_id=?", (context["organization_id"],))
        self.db.audit("preferences.reset", "organization", context["organization_id"], organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"decision_count": before}, after={"decision_count": 0})

    def create_connection_request(self, context: dict[str, Any], target_profile_id: str, opportunity_id: str, message: str, requested_role: str, capabilities: list[str]) -> str:
        target = self.db.one("SELECT id,organization_id,user_id FROM profiles WHERE id=? AND searchable=1", (target_profile_id,))
        if not target:
            raise LookupError("Collaborator profile not found")
        if target["organization_id"] == context.get("organization_id") or target["user_id"] == context.get("user_id"):
            raise ValueError("A profile cannot request a connection with itself")
        existing = self.db.one(
            """SELECT id FROM connection_requests WHERE requester_organization_id=? AND target_profile_id=?
               AND COALESCE(opportunity_id,'')=COALESCE(?,'') AND status IN ('pending','accepted')""",
            (context["organization_id"], target_profile_id, opportunity_id or None),
        )
        if existing:
            return str(existing["id"])
        request_id = new_id("conn")
        expires_at = (datetime.now(timezone.utc) + timedelta(days=14)).isoformat()
        self.db.execute(
            """INSERT INTO connection_requests(id,requester_user_id,requester_organization_id,target_profile_id,opportunity_id,message,
                   requested_role,capabilities_sought_json,status,created_at,expires_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (request_id, context["user_id"], context["organization_id"], target_profile_id, opportunity_id or None, message[:1000], requested_role[:120], json_text(capabilities), "pending", utc_now(), expires_at),
        )
        self.db.audit("connection.requested", "connection_request", request_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"target_profile_id": target_profile_id, "opportunity_id": opportunity_id, "requested_role": requested_role})
        return request_id

    def connection(self, request_id: str):
        return self.db.one("SELECT * FROM connection_requests WHERE id=?", (request_id,))

    def list_connections(self, context: dict[str, Any]) -> list[dict[str, Any]]:
        self.db.execute(
            "UPDATE connection_requests SET status='expired' WHERE status='pending' AND expires_at IS NOT NULL AND expires_at<?",
            (utc_now(),),
        )
        rows = self.db.all(
            """SELECT c.*,p.display_name target_name,o.title opportunity_title FROM connection_requests c
               JOIN profiles p ON p.id=c.target_profile_id LEFT JOIN opportunities o ON o.id=c.opportunity_id
               WHERE c.requester_organization_id=? OR p.organization_id=? OR p.user_id=? ORDER BY c.created_at DESC""",
            (context["organization_id"], context["organization_id"], context["user_id"]),
        )
        return [dict(row) for row in rows]

    def withdraw_connection(self, context: dict[str, Any], request_id: str) -> None:
        row = self.db.one("SELECT * FROM connection_requests WHERE id=?", (request_id,))
        if not row:
            raise LookupError("Connection request not found")
        if row["requester_user_id"] != context["user_id"] or row["requester_organization_id"] != context["organization_id"]:
            raise PermissionError("Only the requester can withdraw this connection")
        if row["status"] != "pending":
            raise ValueError("Only a pending connection can be withdrawn")
        self.db.execute(
            "UPDATE connection_requests SET status='withdrawn',withdrawn_at=? WHERE id=?",
            (utc_now(), request_id),
        )
        self.db.audit(
            "connection.withdrawn", "connection_request", request_id,
            organization_id=context["organization_id"], actor_user_id=context["user_id"],
            before={"status": "pending"}, after={"status": "withdrawn"},
        )

    def respond_connection(self, context: dict[str, Any], request_id: str, status: str, *, demo_override: bool = False) -> None:
        if status not in {"accepted", "declined"}:
            raise ValueError("Connection response must be accepted or declined")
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

    def team_members_are_authorized(self, context: dict[str, Any], opportunity_id: str, member_profile_ids: list[str]) -> bool:
        for profile_id in set(member_profile_ids):
            profile_row = self.db.one("SELECT organization_id,user_id FROM profiles WHERE id=?", (profile_id,))
            if not profile_row:
                return False
            if profile_row["organization_id"] == context["organization_id"] or profile_row["user_id"] == context["user_id"]:
                continue
            accepted = self.db.one(
                """SELECT id FROM connection_requests WHERE requester_organization_id=? AND opportunity_id=?
                   AND target_profile_id=? AND status='accepted' ORDER BY responded_at DESC LIMIT 1""",
                (context["organization_id"], opportunity_id, profile_id),
            )
            if not accepted:
                return False
        return True

    def create_team(self, context: dict[str, Any], opportunity_id: str, name: str, member_profile_ids: list[str], member_roles: dict[str, str] | None = None) -> str:
        if not member_profile_ids:
            raise ValueError("A pursuit team requires at least one collaborator")
        if not self.team_members_are_authorized(context, opportunity_id, member_profile_ids):
            raise PermissionError("Every external team member requires an accepted opportunity-specific connection")
        team_id = new_id("team")
        member_roles = member_roles or {}
        primary = self.organization_profile(context["organization_id"])
        with self.db.connect() as conn:
            conn.execute("INSERT INTO teams(id,organization_id,opportunity_id,name,owner_user_id,status,created_at) VALUES(?,?,?,?,?,'forming',?)", (team_id, context["organization_id"], opportunity_id, name[:180], context["user_id"], utc_now()))
            all_ids = list(dict.fromkeys([primary.id, *member_profile_ids]))
            for profile_id in all_ids:
                profile = self.profile(profile_id)
                if profile:
                    role = "Lead" if profile_id == primary.id else str(member_roles.get(profile_id) or "Specialist partner")[:120]
                    conn.execute("INSERT INTO team_members(team_id,profile_id,role,capabilities_json,joined_at) VALUES(?,?,?,?,?)", (team_id, profile_id, role, json_text(profile.capabilities), utc_now()))
            if member_profile_ids:
                placeholders = ",".join("?" for _ in member_profile_ids)
                conn.execute(
                    f"""UPDATE connection_requests SET status='converted-to-pursuit',converted_at=?,converted_team_id=?
                        WHERE requester_organization_id=? AND opportunity_id=? AND status='accepted'
                        AND target_profile_id IN ({placeholders})""",
                    (utc_now(), team_id, context["organization_id"], opportunity_id, *member_profile_ids),
                )
        self.db.audit("team.created", "team", team_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"opportunity_id": opportunity_id, "members": member_profile_ids, "roles": member_roles})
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
            self.ensure_pursuit_governance(context, str(existing["id"]))
            return str(existing["id"])
        opportunity = self.opportunity(opportunity_id)
        if not opportunity:
            raise LookupError("Opportunity not found")
        pursuit_id = new_id("pur")
        now = utc_now()
        self.db.execute(
            """INSERT INTO pursuits(id,organization_id,opportunity_id,team_id,owner_user_id,title,status,current_evaluation_id,remaining_gaps_json,created_at,updated_at,lane,workflow_state,workflow_version)
               VALUES(?,?,?,?,?,?,'undecided',?,?,?,?,?,?,?)""",
            (pursuit_id, context["organization_id"], opportunity_id, team_id, context["user_id"], opportunity.title,
             evaluation_id, json_text(remaining_gaps), now, now, lane_for_family(opportunity.family.value),
             "REQUIREMENTS_REVIEW" if team_id else "ELIGIBILITY_REVIEW", "workflow-1.0"),
        )
        templates = {
            "PROCUREMENT": [("Confirm official notice and amendments", "high"), ("Resolve mandatory capability gaps", "high"), ("Draft bid/no-bid brief", "medium"), ("Assign compliance review", "high")],
            "GRANT": [("Confirm official funding notice", "high"), ("Verify applicant and partner eligibility", "high"), ("Document cost-share readiness", "high"), ("Draft grant go/no-go brief", "medium")],
            "SBA_PROGRAM": [("Confirm program requirements", "high"), ("Collect readiness documentation", "high"), ("Resolve missing eligibility information", "high"), ("Select human engagement decision", "medium")],
            "COLLABORATION": [("Confirm collaborator availability", "high"), ("Agree opportunity-specific role", "high"), ("Review disclosure boundaries", "high"), ("Record human teaming decision", "medium")],
        }
        for title, priority in templates[opportunity.family.value]:
            self.db.execute("INSERT INTO pursuit_tasks(id,pursuit_id,title,completed,status,priority,created_at,updated_at) VALUES(?,?,?,0,'open',?,?,?)", (new_id("task"), pursuit_id, title, priority, now, now))
        if opportunity.family.value == "SBA_PROGRAM":
            self.db.execute(
                """INSERT OR IGNORE INTO sba_program_engagements(id,organization_id,opportunity_id,owner_user_id,status,missing_information_json,preparation_steps_json,created_at,updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?)""",
                (new_id("sba"), context["organization_id"], opportunity_id, context["user_id"], "DISCOVERED",
                 json_text(["Confirm program-specific documentation readiness"]),
                 json_text(opportunity.documentation_requirements), now, now),
            )
        self.db.audit("pursuit.created", "pursuit", pursuit_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"opportunity_id": opportunity_id, "team_id": team_id})
        self.ensure_pursuit_governance(context, pursuit_id)
        return pursuit_id

    def _profile_satisfies_requirement(self, profile: ProfileSnapshot, requirement: dict[str, Any]) -> bool:
        if requirement["requirement_type"] == "deadline":
            return True
        values = [*profile.capabilities, *profile.technologies, *profile.certifications, profile.clearance, *profile.socioeconomic_designations]
        target = normalize_capability_text(requirement["normalized_name"])
        canonical_values = [normalize_capability_text(self.ontology.canonical_name(value)) for value in values if value]
        canonical_target = normalize_capability_text(self.ontology.canonical_name(requirement["normalized_name"]))
        return any(canonical_target == value or canonical_target in value or value in canonical_target for value in canonical_values if value) or target in canonical_values

    def ensure_pursuit_governance(self, context: dict[str, Any], pursuit_id: str) -> None:
        pursuit = self.db.one("SELECT * FROM pursuits WHERE id=? AND organization_id=?", (pursuit_id, context["organization_id"]))
        if not pursuit:
            raise PermissionError("Pursuit is outside this organization")
        profiles = [self.organization_profile(context["organization_id"])]
        if pursuit["team_id"]:
            team = self.team(context, pursuit["team_id"])
            if team:
                profiles = [ProfileSnapshot.model_validate(member["profile"]) for member in team["members"]]
        now = utc_now()
        for requirement in self.requirements(pursuit["opportunity_id"]):
            satisfied_by = next((profile.id for profile in profiles if self._profile_satisfies_requirement(profile, requirement)), None)
            if requirement["requirement_type"] in {"deadline", "eligibility"}:
                status = "understood"
            elif satisfied_by:
                status = "satisfied"
            elif requirement["mandatory"]:
                status = "blocked"
            else:
                status = "unknown"
            matrix_id = "matrix_" + hashlib.sha256(f"{pursuit_id}|{requirement['id']}".encode()).hexdigest()[:16]
            self.db.execute(
                """INSERT INTO pursuit_requirements(id,pursuit_id,requirement_id,status,satisfied_by_profile_id,risk_level,updated_at)
                   VALUES(?,?,?,?,?,?,?) ON CONFLICT(pursuit_id,requirement_id) DO UPDATE SET
                   status=CASE WHEN pursuit_requirements.reviewer_confirmed=1 THEN pursuit_requirements.status ELSE excluded.status END,
                   satisfied_by_profile_id=CASE WHEN pursuit_requirements.reviewer_confirmed=1 THEN pursuit_requirements.satisfied_by_profile_id ELSE excluded.satisfied_by_profile_id END,
                   updated_at=excluded.updated_at""",
                (matrix_id, pursuit_id, requirement["id"], status, satisfied_by, "high" if requirement["mandatory"] and not satisfied_by else "low", now),
            )
        evaluation = self.latest_evaluation(context["organization_id"], pursuit["opportunity_id"])
        if evaluation:
            for risk in evaluation.risks:
                risk_id = "risk_" + hashlib.sha256(f"{pursuit_id}|{risk}".encode()).hexdigest()[:16]
                self.db.execute(
                    "INSERT OR IGNORE INTO pursuit_risks(id,pursuit_id,risk,likelihood,impact,mitigation,status,evidence,created_at,updated_at) VALUES(?,?,?,'medium','high','Assign an owner and verify against source evidence.','open',?,?,?)",
                    (risk_id, pursuit_id, risk, "Evaluation " + evaluation.evaluation_version, now, now),
                )
        checkpoints = ["initial review", "eligibility confirmed", "team required", "team assembled", "requirements understood", "go/no-go review", "response preparation", "ready for submission", "submitted"]
        for checkpoint in checkpoints:
            checkpoint_id = "checkpoint_" + hashlib.sha256(f"{pursuit_id}|{checkpoint}".encode()).hexdigest()[:16]
            status = "complete" if checkpoint == "initial review" else "pending"
            self.db.execute(
                "INSERT OR IGNORE INTO pursuit_checkpoints(id,pursuit_id,checkpoint,status,human_required,completed_by_user_id,completed_at,created_at) VALUES(?,?,?,?,1,?,?,?)",
                (checkpoint_id, pursuit_id, checkpoint, status, context["user_id"] if status == "complete" else None, now if status == "complete" else None, now),
            )
        opportunity = self.opportunity(pursuit["opportunity_id"])
        if opportunity:
            for contact in opportunity.contacts:
                contact_id = "contact_" + hashlib.sha256(f"{pursuit_id}|{json_text(contact)}".encode()).hexdigest()[:16]
                self.db.execute(
                    "INSERT OR IGNORE INTO pursuit_contacts(id,pursuit_id,contact_type,display_name,organization,public_details,source,created_at) VALUES(?,?,?,?,?,?,?,?)",
                    (contact_id, pursuit_id, contact.get("role", "Source contact"), contact.get("name", "Official notice contact"), opportunity.agency, contact.get("email", "Confirm in official notice"), opportunity.source, now),
                )

    def pursuit(self, context: dict[str, Any], pursuit_id: str) -> dict[str, Any] | None:
        row = self.db.one(
            """SELECT p.*,o.normalized_json,e.evaluation_json FROM pursuits p JOIN opportunities o ON o.id=p.opportunity_id
               LEFT JOIN evaluations e ON e.id=p.current_evaluation_id WHERE p.id=? AND p.organization_id=?""",
            (pursuit_id, context["organization_id"]),
        )
        if not row:
            return None
        tasks = [dict(item) for item in self.db.all("SELECT * FROM pursuit_tasks WHERE pursuit_id=? ORDER BY CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,created_at", (pursuit_id,))]
        notes = [dict(item) for item in self.db.all("SELECT n.*,u.display_name author_name FROM pursuit_notes n JOIN users u ON u.id=n.author_user_id WHERE pursuit_id=? ORDER BY n.created_at DESC", (pursuit_id,))]
        audit = [dict(item) for item in self.db.all("SELECT * FROM audit_events WHERE organization_id=? AND (object_id=? OR object_id=?) ORDER BY created_at DESC LIMIT 30", (context["organization_id"], pursuit_id, row["opportunity_id"]))]
        requirements = [{**dict(item), "mandatory": bool(item["mandatory"]), "reviewer_confirmed": bool(item["reviewer_confirmed"])} for item in self.db.all(
            """SELECT pr.*,r.requirement_text,r.normalized_name,r.requirement_type,r.mandatory,r.source_location,r.source_passage,
                      owner.display_name assigned_owner,satisfied.display_name satisfied_by
               FROM pursuit_requirements pr JOIN opportunity_requirements r ON r.id=pr.requirement_id
               LEFT JOIN profiles owner ON owner.id=pr.assigned_profile_id LEFT JOIN profiles satisfied ON satisfied.id=pr.satisfied_by_profile_id
               WHERE pr.pursuit_id=? ORDER BY r.mandatory DESC,r.requirement_type,r.normalized_name""", (pursuit_id,))]
        risks = [dict(item) for item in self.db.all("SELECT * FROM pursuit_risks WHERE pursuit_id=? ORDER BY CASE impact WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,created_at", (pursuit_id,))]
        checkpoints = [dict(item) for item in self.db.all("SELECT * FROM pursuit_checkpoints WHERE pursuit_id=? ORDER BY created_at", (pursuit_id,))]
        contacts = [dict(item) for item in self.db.all("SELECT * FROM pursuit_contacts WHERE pursuit_id=? ORDER BY created_at", (pursuit_id,))]
        questions = [dict(item) for item in self.db.all("SELECT * FROM pursuit_questions WHERE pursuit_id=? ORDER BY created_at", (pursuit_id,))]
        brief = self.db.one("SELECT * FROM capture_briefs WHERE pursuit_id=? ORDER BY created_at DESC LIMIT 1", (pursuit_id,))
        return {**dict(row), "opportunity": _load(row["normalized_json"], {}), "evaluation": _load(row["evaluation_json"], {}), "remaining_gaps": _load(row["remaining_gaps_json"], []), "tasks": tasks, "notes": notes, "audit": audit, "requirements": requirements, "risks": risks, "checkpoints": checkpoints, "contacts": contacts, "questions": questions, "capture_brief": dict(brief) if brief else None, "amendments": self.amendments(row["opportunity_id"])}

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

    def transition_pursuit(self, context: dict[str, Any], pursuit_id: str, target: str) -> None:
        target = target.upper()
        row = self.db.one("SELECT workflow_state,lane FROM pursuits WHERE id=? AND organization_id=?", (pursuit_id, context["organization_id"]))
        if not row:
            raise PermissionError("Pursuit is outside this organization")
        current = str(row["workflow_state"])
        require_transition(PURSUIT_TRANSITIONS, current, target)
        now = utc_now()
        human_status = {
            "GO": "go", "NO_GO": "no-go", "SUBMITTED": "submitted",
            "AWARDED": "awarded", "LOST": "lost", "WITHDRAWN": "withdrawn",
        }.get(target)
        with self.db.connect() as conn:
            if human_status:
                conn.execute("UPDATE pursuits SET workflow_state=?,status=?,updated_at=? WHERE id=?", (target, human_status, now, pursuit_id))
            else:
                conn.execute("UPDATE pursuits SET workflow_state=?,updated_at=? WHERE id=?", (target, now, pursuit_id))
            conn.execute(
                "INSERT INTO workflow_transition_events(id,organization_id,object_type,object_id,from_state,to_state,actor_user_id,lane,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
                (new_id("transition"), context["organization_id"], "pursuit", pursuit_id, current, target, context["user_id"], row["lane"], now),
            )
        self.db.audit("pursuit.workflow_transitioned", "pursuit", pursuit_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"workflow_state": current}, after={"workflow_state": target, "status": human_status}, rule_version="workflow-1.0")

    def transition_sba_engagement(self, context: dict[str, Any], engagement_id: str, target: str) -> None:
        target = target.upper()
        row = self.db.one("SELECT * FROM sba_program_engagements WHERE id=? AND organization_id=?", (engagement_id, context["organization_id"]))
        if not row:
            raise PermissionError("SBA engagement is outside this organization")
        current = str(row["status"])
        require_transition(SBA_TRANSITIONS, current, target)
        self.db.execute("UPDATE sba_program_engagements SET status=?,updated_at=? WHERE id=?", (target, utc_now(), engagement_id))
        self.db.audit("sba.workflow_transitioned", "sba_program_engagement", engagement_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"status": current}, after={"status": target}, rule_version="workflow-1.0")

    def toggle_task(self, context: dict[str, Any], pursuit_id: str, task_id: str) -> None:
        row = self.db.one("SELECT t.completed FROM pursuit_tasks t JOIN pursuits p ON p.id=t.pursuit_id WHERE t.id=? AND p.id=? AND p.organization_id=?", (task_id, pursuit_id, context["organization_id"]))
        if not row:
            raise PermissionError("Task is outside this organization")
        completed = 0 if row["completed"] else 1
        self.db.execute("UPDATE pursuit_tasks SET completed=?,status=?,updated_at=? WHERE id=?", (completed, "complete" if completed else "open", utc_now(), task_id))
        self.db.audit("pursuit.task_updated", "pursuit_task", task_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"completed": bool(row["completed"])}, after={"completed": bool(completed)})

    def add_note(self, context: dict[str, Any], pursuit_id: str, body: str) -> None:
        owned = self.db.one("SELECT id FROM pursuits WHERE id=? AND organization_id=?", (pursuit_id, context["organization_id"]))
        if not owned:
            raise PermissionError("Pursuit is outside this organization")
        note_id = new_id("note")
        self.db.execute("INSERT INTO pursuit_notes(id,pursuit_id,author_user_id,body,created_at) VALUES(?,?,?,?,?)", (note_id, pursuit_id, context["user_id"], body[:4000], utc_now()))
        self.db.audit("pursuit.note_added", "pursuit", pursuit_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"note_id": note_id})

    def update_pursuit_requirement(self, context: dict[str, Any], pursuit_id: str, matrix_id: str, values: dict[str, Any]) -> None:
        row = self.db.one("SELECT pr.* FROM pursuit_requirements pr JOIN pursuits p ON p.id=pr.pursuit_id WHERE pr.id=? AND p.id=? AND p.organization_id=?", (matrix_id, pursuit_id, context["organization_id"]))
        if not row:
            raise PermissionError("Requirement is outside this organization")
        status = values.get("status", row["status"])
        if status not in REQUIREMENT_STATES:
            raise ValueError("Invalid requirement status")
        self.db.execute(
            """UPDATE pursuit_requirements SET status=?,assigned_profile_id=?,supporting_artifact=?,due_date=?,risk_level=?,
               reviewer_confirmed=?,reviewer_user_id=?,updated_at=? WHERE id=?""",
            (status, values.get("assigned_profile_id") or row["assigned_profile_id"], str(values.get("supporting_artifact") or row["supporting_artifact"])[:1000],
             values.get("due_date") or row["due_date"], values.get("risk_level") or row["risk_level"], int(bool(values.get("reviewer_confirmed"))),
             context["user_id"] if values.get("reviewer_confirmed") else row["reviewer_user_id"], utc_now(), matrix_id),
        )
        self.db.audit("pursuit.requirement_updated", "pursuit_requirement", matrix_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"status": row["status"]}, after={"status": status, "reviewer_confirmed": bool(values.get("reviewer_confirmed"))})

    def update_checkpoint(self, context: dict[str, Any], pursuit_id: str, checkpoint_id: str, status: str) -> None:
        if status not in {"pending", "complete", "blocked"}:
            raise ValueError("Invalid checkpoint status")
        row = self.db.one("SELECT pc.* FROM pursuit_checkpoints pc JOIN pursuits p ON p.id=pc.pursuit_id WHERE pc.id=? AND p.id=? AND p.organization_id=?", (checkpoint_id, pursuit_id, context["organization_id"]))
        if not row:
            raise PermissionError("Checkpoint is outside this organization")
        self.db.execute("UPDATE pursuit_checkpoints SET status=?,completed_by_user_id=?,completed_at=? WHERE id=?", (status, context["user_id"] if status == "complete" else None, utc_now() if status == "complete" else None, checkpoint_id))
        self.db.audit("pursuit.checkpoint_updated", "pursuit_checkpoint", checkpoint_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], before={"status": row["status"]}, after={"status": status})

    def add_pursuit_risk(self, context: dict[str, Any], pursuit_id: str, values: dict[str, Any]) -> str:
        owned = self.db.one("SELECT id FROM pursuits WHERE id=? AND organization_id=?", (pursuit_id, context["organization_id"]))
        if not owned:
            raise PermissionError("Pursuit is outside this organization")
        risk_id = new_id("risk")
        now = utc_now()
        self.db.execute(
            "INSERT INTO pursuit_risks(id,pursuit_id,risk,likelihood,impact,mitigation,status,evidence,review_date,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (risk_id, pursuit_id, str(values.get("risk", ""))[:1000], values.get("likelihood", "medium"), values.get("impact", "medium"), str(values.get("mitigation", ""))[:2000], "open", str(values.get("evidence", ""))[:1000], values.get("review_date"), now, now),
        )
        self.db.audit("pursuit.risk_added", "pursuit_risk", risk_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after={"risk": values.get("risk")})
        return risk_id
