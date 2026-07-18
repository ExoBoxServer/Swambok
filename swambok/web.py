from __future__ import annotations

import json
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from . import APP_NAME, APP_VERSION, TAGLINE
from .config import Settings, load_settings
from .db import Database, new_id, utc_now
from .evaluation import DecisionEngine, merge_profiles
from .field import build_field_nodes, field_modes_for_lane, select_field_items, select_field_signal
from .matching import CollaboratorMatcher
from .models import DecisionAction
from .operations import OpportunityOperations
from .repository import Repository
from .security import verify_password
from .seed import seed_demo
from .team_assembly import TeamAssemblyEngine
from .taxonomy import LANES
from .workflows import PURSUIT_TRANSITIONS


class DecisionPayload(BaseModel):
    opportunity_id: str
    action: DecisionAction
    context: dict[str, Any] = Field(default_factory=dict)


class ConnectionPayload(BaseModel):
    target_profile_id: str
    opportunity_id: str = ""
    message: str = Field(min_length=3, max_length=1000)
    requested_role: str = Field(min_length=2, max_length=120)
    capabilities_sought: list[str] = Field(default_factory=list, max_length=20)


class TeamPayload(BaseModel):
    opportunity_id: str
    name: str = Field(min_length=2, max_length=180)
    member_profile_ids: list[str] = Field(min_length=1, max_length=10)
    member_roles: dict[str, str] = Field(default_factory=dict)


class PursuitPayload(BaseModel):
    opportunity_id: str
    team_id: str | None = None


class StatusPayload(BaseModel):
    status: str


class NotePayload(BaseModel):
    body: str = Field(min_length=1, max_length=4000)


class ProfilePayload(BaseModel):
    display_name: str = Field(min_length=2, max_length=180)
    description: str = Field(default="", max_length=2000)
    location: str = Field(default="", max_length=180)
    availability: str = Field(default="", max_length=180)
    clearance: str = Field(default="", max_length=180)
    capabilities: list[str] = Field(default_factory=list, max_length=50)
    technologies: list[str] = Field(default_factory=list, max_length=50)
    certifications: list[str] = Field(default_factory=list, max_length=50)
    collaboration_preferences: list[str] = Field(default_factory=list, max_length=50)
    service_area: list[str] = Field(default_factory=list, max_length=50)
    naics: list[str] = Field(default_factory=list, max_length=50)
    psc: list[str] = Field(default_factory=list, max_length=50)
    remote_delivery: bool = False
    legal_name: str = Field(default="", max_length=240)
    website: str = Field(default="", max_length=2000)
    employee_range: str = Field(default="", max_length=120)
    revenue_range: str = Field(default="", max_length=120)
    uei: str = Field(default="", max_length=40)
    cage_code: str = Field(default="", max_length=20)
    socioeconomic_designations: list[str] = Field(default_factory=list, max_length=30)
    insurance: list[str] = Field(default_factory=list, max_length=30)
    bonding_capacity: int | None = Field(default=None, ge=0)
    preferred_contract_min: int | None = Field(default=None, ge=0)
    preferred_contract_max: int | None = Field(default=None, ge=0)
    preferred_opportunity_types: list[str] = Field(default_factory=list, max_length=20)
    geographic_preferences: list[str] = Field(default_factory=list, max_length=30)
    available_capacity: str = Field(default="", max_length=240)
    business_development_goals: list[str] = Field(default_factory=list, max_length=30)
    cloud_platforms: list[str] = Field(default_factory=list, max_length=30)
    engagement_preferences: list[str] = Field(default_factory=list, max_length=30)
    portfolio_links: list[str] = Field(default_factory=list, max_length=20)
    sam_registered: bool | None = None


class ExtractionPayload(BaseModel):
    text: str = Field(min_length=10, max_length=24000)
    source: str = Field(default="pasted capability statement", max_length=240)


class RequirementUpdatePayload(BaseModel):
    status: str
    assigned_profile_id: str | None = None
    supporting_artifact: str = Field(default="", max_length=1000)
    due_date: str | None = None
    risk_level: str = "medium"
    reviewer_confirmed: bool = False


class RiskPayload(BaseModel):
    risk: str = Field(min_length=3, max_length=1000)
    likelihood: str = "medium"
    impact: str = "medium"
    mitigation: str = Field(default="", max_length=2000)
    evidence: str = Field(default="", max_length=1000)
    review_date: str | None = None


class WatchPayload(BaseModel):
    watch_type: str = Field(min_length=2, max_length=80)
    target_value: str = Field(min_length=1, max_length=240)


class VisibilityPayload(BaseModel):
    field_name: str = Field(min_length=1, max_length=80)
    visibility: str = Field(min_length=1, max_length=40)


class LanePayload(BaseModel):
    lane: str
    active: bool = True


class OrganizationPayload(BaseModel):
    organization_id: str


class LaneExtensionPayload(BaseModel):
    lane: str
    public_details: dict[str, Any] = Field(default_factory=dict)
    private_details: dict[str, Any] = Field(default_factory=dict)


class MatchFeedbackPayload(BaseModel):
    feedback_type: str
    reason: str = Field(min_length=3, max_length=1000)
    proposed_fact: dict[str, Any] = Field(default_factory=dict)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    db = Database(settings.database_path, settings.migrations_dir)
    db.migrate()
    repo = Repository(db, settings)
    engine = DecisionEngine()
    matcher = CollaboratorMatcher(engine)
    team_assembly = TeamAssemblyEngine(engine)
    operations = OpportunityOperations(repo)
    package_root = Path(__file__).resolve().parent
    templates = Jinja2Templates(directory=str(package_root / "templates"))

    app = FastAPI(title=APP_NAME, version=APP_VERSION, docs_url="/api/docs" if settings.demo_mode else None)
    app.state.settings = settings
    app.state.db = db
    app.state.repo = repo
    app.state.mutation_windows = defaultdict(deque)
    app.mount("/static", StaticFiles(directory=str(package_root / "static")), name="static")

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        if request.method not in {"GET", "HEAD", "OPTIONS"} and request.url.path.startswith("/api/"):
            identity = request.cookies.get("swambok_session") or (request.client.host if request.client else "unknown")
            bucket = app.state.mutation_windows[identity]
            now = time.monotonic()
            while bucket and now - bucket[0] > 60:
                bucket.popleft()
            if len(bucket) >= 120:
                return JSONResponse({"error": "Mutation rate limit exceeded"}, status_code=429, headers={"Retry-After": "60"})
            bucket.append(now)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Cache-Control"] = "no-store" if request.url.path.startswith(("/api/", "/login")) else "private, no-cache"
        return response

    def session_context(request: Request) -> dict[str, Any] | None:
        return repo.context_for_session(request.cookies.get("swambok_session"))

    def require_session(request: Request) -> dict[str, Any]:
        context = session_context(request)
        if not context:
            raise HTTPException(401, "Authentication required")
        return context

    def require_user(request: Request) -> dict[str, Any]:
        context = require_session(request)
        if not context.get("organization_id"):
            raise HTTPException(403, "An organization membership is required for this workflow")
        return context

    def require_admin(request: Request) -> dict[str, Any]:
        context = require_user(request)
        if context["user_role"] != "admin":
            raise HTTPException(403, "Administrator access required")
        return context

    def verify_csrf(request: Request, context: dict[str, Any]) -> None:
        supplied = request.headers.get("X-CSRF-Token", "")
        if not supplied or supplied != context["csrf_token"]:
            raise HTTPException(403, "CSRF validation failed")

    def page(request: Request, template: str, context: dict[str, Any], status_code: int = 200):
        user = session_context(request)
        active_lanes = repo.organization_lanes(user["organization_id"]) if user and user.get("organization_id") else []
        active_lane = user.get("active_lane", "COLLABORATION" if user and not user.get("organization_id") else "PROCUREMENT") if user else ""
        path = request.url.path
        has_organization = bool(user and user.get("organization_id"))
        primary_navigation = []
        secondary_navigation = []
        if user:
            primary_navigation = [
                {"label": "Opportunity Field", "href": "/", "current": path == "/"},
                {"label": "Discover", "href": "/opportunities", "current": path.startswith("/opportunities")},
                {"label": "Decision Deck", "href": "/deck", "current": path == "/deck"},
                {"label": "Collaborators", "href": "/marketplace", "current": path.startswith(("/marketplace", "/collaborators"))},
                {"label": "Connections", "href": "/connections", "current": path == "/connections"},
                {"label": "Pursuits", "href": "/pursuits", "current": path.startswith("/pursuits")},
            ] if has_organization else [
                {"label": "Collaborators", "href": "/marketplace", "current": path.startswith(("/marketplace", "/collaborators"))},
            ]
            if has_organization:
                secondary_navigation = [
                    {"label": "Signals", "href": "/notifications", "current": path == "/notifications"},
                    {"label": "Operations", "href": "/command", "current": path in {"/command", "/compare"}},
                    {"label": "Analytics", "href": "/analytics", "current": path == "/analytics"},
                    {"label": "Settings", "href": "/settings", "current": path == "/settings"},
                ]
                if user.get("user_role") == "admin":
                    secondary_navigation.append({"label": "Administration", "href": "/admin", "current": path == "/admin"})
        unread_notifications = len(repo.notifications(user, unread_only=True)) if has_organization else 0
        common = {
            "request": request,
            "app_name": APP_NAME,
            "version": APP_VERSION,
            "tagline": TAGLINE,
            "user": user,
            "demo_mode": settings.demo_mode,
            "csrf_token": user["csrf_token"] if user else "",
            "lane_catalog": LANES,
            "active_lanes": active_lanes,
            "active_lane": active_lane,
            "user_organizations": repo.organizations_for_user(user["user_id"]) if user else [],
            "primary_navigation": primary_navigation,
            "secondary_navigation": secondary_navigation,
            "unread_notifications": unread_notifications,
        }
        return templates.TemplateResponse(request, template, {**common, **context}, status_code=status_code)

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        if request.url.path.startswith("/api/"):
            return JSONResponse({"error": str(exc.detail)}, status_code=exc.status_code)
        if exc.status_code == 401:
            return RedirectResponse("/login?next=" + request.url.path, status_code=303)
        return page(request, "error.html", {"status": exc.status_code, "message": str(exc.detail)}, exc.status_code)

    @app.get("/healthz")
    def health():
        db_ok = db.one("SELECT 1 ok") is not None
        migration = db.one("SELECT MAX(version) version FROM schema_migrations")
        return {"status": "ok" if db_ok else "error", "database": "ok" if db_ok else "error", "schema": migration["version"] if migration else 0, "mode": "demo" if settings.demo_mode else "live", "version": APP_VERSION}

    @app.get("/login", response_class=HTMLResponse)
    def login_page(request: Request, error: str = ""):
        if session_context(request):
            return RedirectResponse("/", status_code=303)
        return page(request, "login.html", {"error": error})

    @app.post("/login")
    def login(request: Request, email: str = Form(...), password: str = Form(...)):
        if not repo.login_allowed(email):
            raise HTTPException(429, "Too many failed sign-in attempts. Try again later.")
        user = repo.user_by_email(email)
        if not user or not verify_password(password, user["password_hash"]):
            repo.record_login_attempt(email, False)
            return RedirectResponse("/login?error=Invalid+email+or+password", status_code=303)
        repo.record_login_attempt(email, True)
        token, _ = repo.create_session(user["id"])
        response = RedirectResponse("/", status_code=303)
        response.set_cookie("swambok_session", token, httponly=True, samesite="lax", secure=settings.cookie_secure, max_age=settings.session_hours * 3600)
        db.audit("session.login", "user", user["id"], organization_id=None, actor_user_id=user["id"], source="web")
        return response

    @app.post("/demo-login/{account}")
    def demo_login(account: str):
        if not settings.demo_mode:
            raise HTTPException(404, "Demo login is disabled")
        aliases = {"owner": "owner@swambok.demo", "partner": "partner@swambok.demo", "developer": "developer@swambok.demo", "admin": "admin@swambok.demo"}
        user = repo.user_by_email(aliases.get(account, ""))
        if not user:
            raise HTTPException(404, "Demo account not found; run the seed command")
        token, _ = repo.create_session(user["id"])
        response = RedirectResponse("/", status_code=303)
        response.set_cookie("swambok_session", token, httponly=True, samesite="lax", secure=settings.cookie_secure, max_age=settings.session_hours * 3600)
        return response

    @app.post("/logout")
    def logout(request: Request):
        raw = request.cookies.get("swambok_session", "")
        if raw:
            repo.delete_session(raw)
        response = RedirectResponse("/login", status_code=303)
        response.delete_cookie("swambok_session")
        return response

    @app.get("/", response_class=HTMLResponse)
    def dashboard(request: Request, mode: str = "best-fit", presentation: int = 0):
        context = require_session(request)
        if not context.get("organization_id"):
            return RedirectResponse("/my-profile", status_code=303)
        active_lane = context.get("active_lane") or "PROCUREMENT"
        all_items = repo.list_opportunities(context["organization_id"])
        items = [item for item in all_items if item["opportunity"].family.value == active_lane]
        metrics = {"total": len(items), "pursue": 0, "team": 0, "review": 0, "pass": 0}
        for item in items:
            if item["evaluation"]:
                metrics[item["evaluation"].recommendation.value.lower()] += 1
        pursuits = repo.list_pursuits(context)
        decisions = [item for item in items if item["decision"]]
        priority = sorted(items, key=lambda item: (item["evaluation"].fit_score if item["evaluation"] else 0), reverse=True)[:4]
        primary = repo.organization_profile(context["organization_id"])
        candidates = repo.list_profiles(exclude_organization_id=context["organization_id"])
        pursuits_by_opportunity = {item["opportunity_id"] for item in pursuits}
        changed_ids = {row["opportunity_id"] for row in db.all("SELECT DISTINCT opportunity_id FROM opportunity_amendments")}
        cross_lane = items + [item for item in all_items if item["opportunity"].family.value != active_lane]
        visible_items = select_field_items(cross_lane, mode, changed_ids=changed_ids, pursuit_ids=pursuits_by_opportunity)
        field_nodes = build_field_nodes(visible_items)
        for node in field_nodes:
            evaluation = node.get("evaluation")
            node["matches"] = matcher.match(node["opportunity"], primary, evaluation, candidates)[:3] if evaluation else []
        signal = select_field_signal(field_nodes)
        return page(request, "dashboard.html", {
            "metrics": metrics, "priority": priority, "pursuits": pursuits, "decision_count": len(decisions),
            "profile": primary, "field_nodes": field_nodes, "fallback_items": items, "signal": signal, "field_mode": True,
            "field_modes": field_modes_for_lane(active_lane), "active_mode": mode if mode in dict(field_modes_for_lane(active_lane)) else "best-fit",
            "presentation_mode": bool(presentation and settings.demo_mode), "notifications": repo.notifications(context, unread_only=True)[:3],
            "lane": LANES[active_lane],
        })

    @app.get("/opportunities", response_class=HTMLResponse)
    def opportunities(request: Request, keyword: str = "", kind: str = "", family: str = "", agency: str = "", recommendation: str = "", decision: str = ""):
        context = require_user(request)
        filters = {"keyword": keyword, "kind": kind, "family": family or context.get("active_lane", "PROCUREMENT"), "agency": agency, "recommendation": recommendation, "decision": decision}
        items = repo.list_opportunities(context["organization_id"], **filters)
        return page(request, "opportunities.html", {"items": items, "filters": filters})

    @app.get("/deck", response_class=HTMLResponse)
    def deck(request: Request, kind: str = ""):
        context = require_user(request)
        items = repo.list_opportunities(context["organization_id"], kind=kind, family=context.get("active_lane", "PROCUREMENT"))
        undecided = [item for item in items if not item["decision"]]
        return page(request, "deck.html", {"items": undecided or items, "kind": kind})

    @app.get("/opportunities/{opportunity_id}", response_class=HTMLResponse)
    def opportunity_detail(request: Request, opportunity_id: str, objective: str = "fewest"):
        context = require_user(request)
        opportunity = repo.opportunity(opportunity_id)
        if not opportunity:
            raise HTTPException(404, "Opportunity not found")
        evaluation = repo.latest_evaluation(context["organization_id"], opportunity_id)
        primary = repo.organization_profile(context["organization_id"])
        candidates = repo.list_profiles(exclude_organization_id=context["organization_id"])
        matches = matcher.match(opportunity, primary, evaluation, candidates) if evaluation else []
        repo.save_match_records(context["organization_id"], opportunity, primary, matches)
        connections = repo.list_connections(context)
        related = [item for item in connections if item.get("opportunity_id") == opportunity_id]
        proposals = team_assembly.propose(opportunity, primary, evaluation, candidates, objective=objective) if evaluation else []
        return page(request, "opportunity_detail.html", {
            "opportunity": opportunity, "evaluation": evaluation, "matches": matches, "connections": related,
            "requirements": repo.requirements(opportunity_id), "amendments": repo.amendments(opportunity_id),
            "team_proposals": proposals, "team_objectives": TeamAssemblyEngine.OBJECTIVES, "active_objective": objective,
        })

    @app.get("/marketplace", response_class=HTMLResponse)
    def marketplace(request: Request, keyword: str = "", profile_type: str = ""):
        context = require_session(request)
        profiles = repo.list_profiles(exclude_organization_id=context.get("organization_id"), keyword=keyword, profile_type=profile_type)
        return page(request, "marketplace.html", {"profiles": profiles, "keyword": keyword, "profile_type": profile_type})

    @app.get("/my-profile", response_class=HTMLResponse)
    def my_profile(request: Request):
        context = require_session(request)
        profile = repo.owned_profile(context)
        candidates = repo.profile_fact_candidates(context)
        completeness_fields = ["description", "location", "capabilities", "technologies", "certifications", "availability"]
        completeness = round(100 * sum(bool(getattr(profile, field, None)) for field in completeness_fields) / len(completeness_fields)) if profile else 0
        return page(request, "my_profile.html", {"profile": profile, "fact_candidates": candidates, "profile_completeness": completeness, "ontology": repo.ontology.concepts, "profile_visibility": repo.profile_visibility(context), "lane_extensions": profile.lane_extensions if profile else {}})

    @app.get("/collaborators/{profile_id}", response_class=HTMLResponse)
    def collaborator(request: Request, profile_id: str, opportunity_id: str = ""):
        context = require_user(request)
        profile = repo.profile(profile_id)
        if not profile:
            raise HTTPException(404, "Collaborator profile not found")
        opportunity = repo.opportunity(opportunity_id) if opportunity_id else None
        match = None
        match_record_id = None
        if opportunity:
            primary = repo.organization_profile(context["organization_id"])
            evaluation = repo.latest_evaluation(context["organization_id"], opportunity_id)
            if evaluation:
                matches = matcher.match(opportunity, primary, evaluation, [profile])
                match = matches[0] if matches else None
                if match:
                    repo.save_match_records(context["organization_id"], opportunity, primary, [match])
                    match_record_id = repo.match_record_id(context["organization_id"], opportunity.id, primary.id, profile.id, match.input_hash)
        return page(request, "collaborator.html", {"profile": profile, "opportunity": opportunity, "match": match, "match_record_id": match_record_id})

    @app.get("/connections", response_class=HTMLResponse)
    def connections(request: Request):
        context = require_user(request)
        return page(request, "connections.html", {"connections": repo.list_connections(context)})

    @app.get("/pursuits", response_class=HTMLResponse)
    def pursuits(request: Request):
        context = require_user(request)
        return page(request, "pursuits.html", {"pursuits": repo.list_pursuits(context)})

    @app.get("/pursuits/{pursuit_id}", response_class=HTMLResponse)
    def pursuit_detail(request: Request, pursuit_id: str):
        context = require_user(request)
        pursuit = repo.pursuit(context, pursuit_id)
        if not pursuit:
            raise HTTPException(404, "Pursuit not found")
        repo.ensure_pursuit_governance(context, pursuit_id)
        pursuit = repo.pursuit(context, pursuit_id)
        team = repo.team(context, pursuit["team_id"]) if pursuit.get("team_id") else None
        return page(request, "pursuit.html", {"pursuit": pursuit, "team": team, "field_mode": True, "workflow_next": sorted(PURSUIT_TRANSITIONS.get(pursuit["workflow_state"], set()))})

    @app.get("/compare", response_class=HTMLResponse)
    def compare(request: Request, ids: str = ""):
        context = require_user(request)
        selected = [value for value in ids.split(",") if value][:4]
        if not selected:
            selected = [item["opportunity"].id for item in select_field_items(repo.list_opportunities(context["organization_id"]), "best-fit")[:3]]
        return page(request, "compare.html", {"comparisons": operations.compare(context["organization_id"], selected), "selected_ids": selected})

    @app.get("/notifications", response_class=HTMLResponse)
    def notifications(request: Request):
        context = require_user(request)
        return page(request, "notifications.html", {"notifications": repo.notifications(context)})

    @app.get("/analytics", response_class=HTMLResponse)
    def analytics(request: Request):
        context = require_user(request)
        return page(request, "analytics.html", {"analytics": operations.analytics(context), "preferences": operations.preference_profile(context)})

    @app.get("/settings", response_class=HTMLResponse)
    def settings_page(request: Request):
        context = require_user(request)
        profile = repo.organization_profile(context["organization_id"])
        return page(request, "settings.html", {
            "profile": profile,
            "profile_visibility": repo.profile_visibility(context),
            "preferences": operations.preference_profile(context),
        })

    @app.get("/command", response_class=HTMLResponse)
    def command_search(request: Request, q: str = ""):
        context = require_user(request)
        results = operations.search(context, q) if q else {"opportunities": [], "profiles": [], "pursuits": [], "requirements": [], "tasks": []}
        return page(request, "command.html", {"query": q, "results": results})

    @app.get("/presentation", response_class=HTMLResponse)
    def presentation(request: Request):
        require_user(request)
        if not settings.demo_mode:
            raise HTTPException(404, "Presentation mode is available only with deterministic fixtures")
        return RedirectResponse("/?presentation=1", status_code=303)

    @app.get("/pursuits/{pursuit_id}/capture-brief", response_class=PlainTextResponse)
    def capture_brief_download(request: Request, pursuit_id: str):
        context = require_user(request)
        pursuit = repo.pursuit(context, pursuit_id)
        if not pursuit:
            raise HTTPException(404, "Pursuit not found")
        brief = pursuit.get("capture_brief") or operations.create_capture_brief(context, pursuit_id)
        content = brief.get("content_markdown", "")
        return PlainTextResponse(content, media_type="text/markdown", headers={"Content-Disposition": f'attachment; filename="swambok-capture-{pursuit_id}.md"'})

    @app.get("/admin", response_class=HTMLResponse)
    def admin(request: Request):
        require_admin(request)
        stats = {
            "users": db.one("SELECT COUNT(*) count FROM users")["count"],
            "opportunities": db.one("SELECT COUNT(*) count FROM opportunities")["count"],
            "audit_events": db.one("SELECT COUNT(*) count FROM audit_events")["count"],
        }
        sources = repo.source_health()
        users = [dict(row) for row in db.all("SELECT id,email,display_name,role,active,created_at FROM users ORDER BY display_name")]
        flags = [dict(row) for row in db.all("SELECT * FROM feature_flags ORDER BY name")]
        aliases = [dict(row) for row in db.all("SELECT a.*,c.canonical_name FROM capability_aliases a JOIN capability_concepts c ON c.id=a.capability_id ORDER BY a.alias")]
        return page(request, "admin.html", {"stats": stats, "sources": sources, "users": users, "flags": flags, "aliases": aliases})

    @app.post("/api/decisions")
    def api_decision(request: Request, payload: DecisionPayload):
        context = require_user(request)
        verify_csrf(request, context)
        opportunity = repo.opportunity(payload.opportunity_id)
        evaluation = repo.latest_evaluation(context["organization_id"], payload.opportunity_id)
        if not opportunity or not evaluation:
            raise HTTPException(404, "Opportunity or evaluation not found")
        decision_id = repo.record_decision(context, opportunity.id, payload.action.value, evaluation.fit_score, evaluation.evaluation_version, payload.context)
        pursuit_url = ""
        if payload.action == DecisionAction.PURSUE:
            gaps = [gap.capability for gap in evaluation.capability_gaps if gap.status == "missing"]
            pursuit_id = repo.create_or_get_pursuit(context, opportunity.id, None, evaluation.id, gaps)
            pursuit_url = f"/pursuits/{pursuit_id}"
        return {"ok": True, "decision_id": decision_id, "action": payload.action.value, "pursuit_url": pursuit_url, "team_url": f"/opportunities/{opportunity.id}#team" if payload.action == DecisionAction.TEAM_UP else ""}

    @app.post("/api/preferences/reset")
    def api_reset(request: Request):
        context = require_user(request)
        verify_csrf(request, context)
        repo.reset_preferences(context)
        return {"ok": True}

    @app.post("/api/profile/visibility")
    def api_profile_visibility(request: Request, payload: VisibilityPayload):
        context = require_session(request)
        verify_csrf(request, context)
        try:
            repo.update_profile_visibility(context, payload.field_name, payload.visibility)
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {"ok": True, "field_name": payload.field_name, "visibility": payload.visibility}

    @app.post("/api/lanes/select")
    def api_lane_select(request: Request, payload: LanePayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.set_active_lane(context, payload.lane)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {"ok": True, "lane": payload.lane.upper(), "next": "/"}

    @app.post("/api/lanes/activation")
    def api_lane_activation(request: Request, payload: LanePayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.activate_lane(context, payload.lane, active=payload.active)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {"ok": True, "lane": payload.lane.upper(), "active": payload.active}

    @app.post("/api/organizations/select")
    def api_organization_select(request: Request, payload: OrganizationPayload):
        context = require_session(request)
        verify_csrf(request, context)
        try:
            repo.set_active_organization(context, payload.organization_id)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        return {"ok": True, "organization_id": payload.organization_id, "next": "/"}

    @app.post("/api/profile/lane-extension")
    def api_lane_extension(request: Request, payload: LaneExtensionPayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.update_lane_extension(context, payload.lane, payload.public_details, payload.private_details)
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {"ok": True, "lane": payload.lane.upper()}

    @app.post("/api/matches/{match_record_id}/feedback")
    def api_match_feedback(request: Request, match_record_id: str, payload: MatchFeedbackPayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            feedback_id = repo.record_match_feedback(context, match_record_id, payload.feedback_type, payload.reason, payload.proposed_fact)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {"ok": True, "feedback_id": feedback_id}

    @app.post("/api/connections")
    def api_connection(request: Request, payload: ConnectionPayload):
        context = require_user(request)
        verify_csrf(request, context)
        if not repo.profile(payload.target_profile_id):
            raise HTTPException(404, "Target profile not found")
        request_id = repo.create_connection_request(context, payload.target_profile_id, payload.opportunity_id, payload.message, payload.requested_role, payload.capabilities_sought)
        return {"ok": True, "request_id": request_id, "connections_url": "/connections"}

    @app.post("/api/connections/{request_id}/respond")
    def api_respond(request: Request, request_id: str, payload: StatusPayload):
        context = require_user(request)
        verify_csrf(request, context)
        if payload.status not in {"accepted", "declined"}:
            raise HTTPException(400, "Response must be accepted or declined")
        try:
            repo.respond_connection(context, request_id, payload.status)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        return {"ok": True, "status": payload.status}

    @app.post("/api/connections/{request_id}/demo-accept")
    def api_demo_accept(request: Request, request_id: str):
        context = require_user(request)
        verify_csrf(request, context)
        if not settings.demo_mode:
            raise HTTPException(404, "Demo acceptance is disabled")
        repo.respond_connection(context, request_id, "accepted", demo_override=True)
        return {"ok": True, "status": "accepted"}

    @app.post("/api/connections/{request_id}/withdraw")
    def api_withdraw_connection(request: Request, request_id: str):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.withdraw_connection(context, request_id)
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from exc
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return {"ok": True, "status": "withdrawn"}

    @app.post("/api/teams")
    def api_team(request: Request, payload: TeamPayload):
        context = require_user(request)
        verify_csrf(request, context)
        opportunity = repo.opportunity(payload.opportunity_id)
        if not opportunity:
            raise HTTPException(404, "Opportunity not found")
        if not repo.team_members_are_authorized(context, opportunity.id, payload.member_profile_ids):
            raise HTTPException(409, "Every external team member must accept an opportunity-specific connection first")
        team_id = repo.create_team(context, opportunity.id, payload.name, payload.member_profile_ids, payload.member_roles)
        primary = repo.organization_profile(context["organization_id"])
        members = [profile for profile_id in payload.member_profile_ids if (profile := repo.profile(profile_id))]
        combined = engine.evaluate(opportunity, merge_profiles(primary, members))
        combined.model_version = "deterministic-combined-team"
        repo.save_evaluation(context["organization_id"], combined)
        gaps = [gap.capability for gap in combined.capability_gaps if gap.status == "missing"]
        pursuit_id = repo.create_or_get_pursuit(context, opportunity.id, team_id, combined.id, gaps)
        return {"ok": True, "team_id": team_id, "combined_fit": combined.fit_score, "combined_confidence": combined.confidence_score, "combined_readiness": combined.readiness_score, "combined_eligibility": combined.eligibility_state, "remaining_gaps": gaps, "pursuit_url": f"/pursuits/{pursuit_id}"}

    @app.post("/api/pursuits")
    def api_pursuit(request: Request, payload: PursuitPayload):
        context = require_user(request)
        verify_csrf(request, context)
        evaluation = repo.latest_evaluation(context["organization_id"], payload.opportunity_id)
        if not evaluation:
            raise HTTPException(404, "Evaluation not found")
        gaps = [gap.capability for gap in evaluation.capability_gaps if gap.status == "missing"]
        pursuit_id = repo.create_or_get_pursuit(context, payload.opportunity_id, payload.team_id, evaluation.id, gaps)
        return {"ok": True, "pursuit_url": f"/pursuits/{pursuit_id}"}

    @app.post("/api/pursuits/{pursuit_id}/status")
    def api_pursuit_status(request: Request, pursuit_id: str, payload: StatusPayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.update_pursuit_status(context, pursuit_id, payload.status)
        except (PermissionError, ValueError) as exc:
            raise HTTPException(403 if isinstance(exc, PermissionError) else 400, str(exc)) from exc
        return {"ok": True, "status": payload.status}

    @app.post("/api/pursuits/{pursuit_id}/workflow")
    def api_pursuit_workflow(request: Request, pursuit_id: str, payload: StatusPayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.transition_pursuit(context, pursuit_id, payload.status)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        return {"ok": True, "workflow_state": payload.status.upper()}

    @app.post("/api/sba-engagements/{engagement_id}/workflow")
    def api_sba_workflow(request: Request, engagement_id: str, payload: StatusPayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.transition_sba_engagement(context, engagement_id, payload.status)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        return {"ok": True, "status": payload.status.upper()}

    @app.post("/api/pursuits/{pursuit_id}/tasks/{task_id}")
    def api_task(request: Request, pursuit_id: str, task_id: str):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.toggle_task(context, pursuit_id, task_id)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        return {"ok": True}

    @app.post("/api/pursuits/{pursuit_id}/notes")
    def api_note(request: Request, pursuit_id: str, payload: NotePayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.add_note(context, pursuit_id, payload.body)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        return {"ok": True}

    @app.post("/api/my-profile")
    def api_my_profile(request: Request, payload: ProfilePayload):
        context = require_session(request)
        verify_csrf(request, context)
        profile = repo.update_owned_profile(context, payload.model_dump())
        return {"ok": True, "profile_id": profile.id}

    @app.post("/api/my-profile/extract")
    def api_profile_extract(request: Request, payload: ExtractionPayload):
        context = require_session(request)
        verify_csrf(request, context)
        result = repo.extract_profile_candidates(context, payload.text, payload.source)
        return {"ok": True, "candidate_count": len(result["candidates"]), "warnings": result["warnings"]}

    @app.post("/api/my-profile/candidates/{candidate_id}/confirm")
    def api_profile_confirm(request: Request, candidate_id: str):
        context = require_session(request)
        verify_csrf(request, context)
        try:
            profile = repo.confirm_profile_candidate(context, candidate_id)
        except (PermissionError, ValueError) as exc:
            raise HTTPException(403 if isinstance(exc, PermissionError) else 400, str(exc)) from exc
        return {"ok": True, "profile_id": profile.id}

    @app.post("/api/pursuits/{pursuit_id}/requirements/{matrix_id}")
    def api_requirement_update(request: Request, pursuit_id: str, matrix_id: str, payload: RequirementUpdatePayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.update_pursuit_requirement(context, pursuit_id, matrix_id, payload.model_dump())
        except (PermissionError, ValueError) as exc:
            raise HTTPException(403 if isinstance(exc, PermissionError) else 400, str(exc)) from exc
        return {"ok": True, "status": payload.status}

    @app.post("/api/pursuits/{pursuit_id}/checkpoints/{checkpoint_id}")
    def api_checkpoint_update(request: Request, pursuit_id: str, checkpoint_id: str, payload: StatusPayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.update_checkpoint(context, pursuit_id, checkpoint_id, payload.status)
        except (PermissionError, ValueError) as exc:
            raise HTTPException(403 if isinstance(exc, PermissionError) else 400, str(exc)) from exc
        return {"ok": True, "status": payload.status}

    @app.post("/api/pursuits/{pursuit_id}/risks")
    def api_risk_create(request: Request, pursuit_id: str, payload: RiskPayload):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            risk_id = repo.add_pursuit_risk(context, pursuit_id, payload.model_dump())
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        return {"ok": True, "risk_id": risk_id}

    @app.post("/api/pursuits/{pursuit_id}/capture-brief")
    def api_capture_brief(request: Request, pursuit_id: str):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            brief = operations.create_capture_brief(context, pursuit_id)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        return {"ok": True, "brief_id": brief["id"], "download_url": f"/pursuits/{pursuit_id}/capture-brief"}

    @app.post("/api/notifications/{notification_id}/read")
    def api_notification_read(request: Request, notification_id: str):
        context = require_user(request)
        verify_csrf(request, context)
        try:
            repo.mark_notification_read(context, notification_id)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        return {"ok": True}

    @app.post("/api/watches")
    def api_watch(request: Request, payload: WatchPayload):
        context = require_user(request)
        verify_csrf(request, context)
        watch_id = new_id("watch")
        try:
            db.execute(
                "INSERT INTO watches(id,organization_id,owner_user_id,watch_type,target_value,active,created_at) VALUES(?,?,?,?,?,1,?)",
                (watch_id, context["organization_id"], context["user_id"], payload.watch_type, payload.target_value, utc_now()),
            )
        except Exception as exc:
            if "UNIQUE" not in str(exc).upper():
                raise
            row = db.one("SELECT id FROM watches WHERE organization_id=? AND owner_user_id=? AND watch_type=? AND target_value=?", (context["organization_id"], context["user_id"], payload.watch_type, payload.target_value))
            watch_id = row["id"]
        db.audit("watch.created", "watch", watch_id, organization_id=context["organization_id"], actor_user_id=context["user_id"], after=payload.model_dump())
        return {"ok": True, "watch_id": watch_id}

    @app.post("/api/presentation/reset")
    def api_presentation_reset(request: Request):
        context = require_user(request)
        verify_csrf(request, context)
        if not settings.demo_mode:
            raise HTTPException(404, "Presentation reset is available only in deterministic demo mode")
        seed_demo(db, settings, reset=True)
        user = repo.user_by_email("owner@swambok.demo")
        token, _ = repo.create_session(user["id"])
        response = JSONResponse({"ok": True, "next": "/?presentation=1"})
        response.set_cookie("swambok_session", token, httponly=True, samesite="lax", secure=settings.cookie_secure, max_age=settings.session_hours * 3600)
        return response

    @app.post("/api/admin/users/{user_id}/active")
    def api_user_active(request: Request, user_id: str, payload: StatusPayload):
        context = require_admin(request)
        verify_csrf(request, context)
        if payload.status not in {"active", "inactive"}:
            raise HTTPException(400, "User status must be active or inactive")
        if user_id == context["user_id"]:
            raise HTTPException(400, "Administrators cannot deactivate their own active session")
        active = payload.status == "active"
        row = db.one("SELECT active FROM users WHERE id=?", (user_id,))
        if not row:
            raise HTTPException(404, "User not found")
        db.execute("UPDATE users SET active=? WHERE id=?", (int(active), user_id))
        db.audit("user.moderated", "user", user_id, organization_id=context.get("organization_id"), actor_user_id=context["user_id"], before={"active": bool(row["active"])}, after={"active": active})
        return {"ok": True, "active": active}

    return app
