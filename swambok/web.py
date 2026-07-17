from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from . import APP_NAME, APP_VERSION, TAGLINE
from .config import Settings, load_settings
from .db import Database
from .evaluation import DecisionEngine, merge_profiles
from .field import build_field_nodes, select_field_signal
from .matching import CollaboratorMatcher
from .models import DecisionAction
from .repository import Repository
from .security import verify_password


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


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    db = Database(settings.database_path, settings.migrations_dir)
    db.migrate()
    repo = Repository(db, settings)
    engine = DecisionEngine()
    matcher = CollaboratorMatcher(engine)
    package_root = Path(__file__).resolve().parent
    templates = Jinja2Templates(directory=str(package_root / "templates"))

    app = FastAPI(title=APP_NAME, version=APP_VERSION, docs_url="/api/docs" if settings.demo_mode else None)
    app.state.settings = settings
    app.state.db = db
    app.state.repo = repo
    app.mount("/static", StaticFiles(directory=str(package_root / "static")), name="static")

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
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
        common = {
            "request": request,
            "app_name": APP_NAME,
            "version": APP_VERSION,
            "tagline": TAGLINE,
            "user": user,
            "demo_mode": settings.demo_mode,
            "csrf_token": user["csrf_token"] if user else "",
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
        user = repo.user_by_email(email)
        if not user or not verify_password(password, user["password_hash"]):
            return RedirectResponse("/login?error=Invalid+email+or+password", status_code=303)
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
    def dashboard(request: Request):
        context = require_session(request)
        if not context.get("organization_id"):
            return RedirectResponse("/my-profile", status_code=303)
        items = repo.list_opportunities(context["organization_id"])
        metrics = {"total": len(items), "pursue": 0, "team": 0, "review": 0, "pass": 0}
        for item in items:
            if item["evaluation"]:
                metrics[item["evaluation"].recommendation.value.lower()] += 1
        pursuits = repo.list_pursuits(context)
        decisions = [item for item in items if item["decision"]]
        priority = sorted(items, key=lambda item: (item["evaluation"].fit_score if item["evaluation"] else 0), reverse=True)[:4]
        primary = repo.organization_profile(context["organization_id"])
        candidates = repo.list_profiles(exclude_organization_id=context["organization_id"])
        field_nodes = build_field_nodes(items)
        for node in field_nodes:
            evaluation = node.get("evaluation")
            node["matches"] = matcher.match(node["opportunity"], primary, evaluation, candidates)[:3] if evaluation else []
        signal = select_field_signal(field_nodes)
        return page(request, "dashboard.html", {
            "metrics": metrics, "priority": priority, "pursuits": pursuits, "decision_count": len(decisions),
            "profile": primary, "field_nodes": field_nodes, "signal": signal, "field_mode": True,
        })

    @app.get("/opportunities", response_class=HTMLResponse)
    def opportunities(request: Request, keyword: str = "", kind: str = "", agency: str = "", recommendation: str = "", decision: str = ""):
        context = require_user(request)
        filters = {"keyword": keyword, "kind": kind, "agency": agency, "recommendation": recommendation, "decision": decision}
        items = repo.list_opportunities(context["organization_id"], **filters)
        return page(request, "opportunities.html", {"items": items, "filters": filters})

    @app.get("/deck", response_class=HTMLResponse)
    def deck(request: Request, kind: str = ""):
        context = require_user(request)
        items = repo.list_opportunities(context["organization_id"], kind=kind)
        undecided = [item for item in items if not item["decision"]]
        return page(request, "deck.html", {"items": undecided or items, "kind": kind})

    @app.get("/opportunities/{opportunity_id}", response_class=HTMLResponse)
    def opportunity_detail(request: Request, opportunity_id: str):
        context = require_user(request)
        opportunity = repo.opportunity(opportunity_id)
        if not opportunity:
            raise HTTPException(404, "Opportunity not found")
        evaluation = repo.latest_evaluation(context["organization_id"], opportunity_id)
        primary = repo.organization_profile(context["organization_id"])
        candidates = repo.list_profiles(exclude_organization_id=context["organization_id"])
        matches = matcher.match(opportunity, primary, evaluation, candidates) if evaluation else []
        connections = repo.list_connections(context)
        related = [item for item in connections if item.get("opportunity_id") == opportunity_id]
        return page(request, "opportunity_detail.html", {"opportunity": opportunity, "evaluation": evaluation, "matches": matches, "connections": related})

    @app.get("/marketplace", response_class=HTMLResponse)
    def marketplace(request: Request, keyword: str = "", profile_type: str = ""):
        context = require_session(request)
        profiles = repo.list_profiles(exclude_organization_id=context.get("organization_id"), keyword=keyword, profile_type=profile_type)
        return page(request, "marketplace.html", {"profiles": profiles, "keyword": keyword, "profile_type": profile_type})

    @app.get("/my-profile", response_class=HTMLResponse)
    def my_profile(request: Request):
        context = require_session(request)
        profile = repo.owned_profile(context)
        return page(request, "my_profile.html", {"profile": profile})

    @app.get("/collaborators/{profile_id}", response_class=HTMLResponse)
    def collaborator(request: Request, profile_id: str, opportunity_id: str = ""):
        context = require_user(request)
        profile = repo.profile(profile_id)
        if not profile:
            raise HTTPException(404, "Collaborator profile not found")
        opportunity = repo.opportunity(opportunity_id) if opportunity_id else None
        match = None
        if opportunity:
            primary = repo.organization_profile(context["organization_id"])
            evaluation = repo.latest_evaluation(context["organization_id"], opportunity_id)
            if evaluation:
                matches = matcher.match(opportunity, primary, evaluation, [profile])
                match = matches[0] if matches else None
        return page(request, "collaborator.html", {"profile": profile, "opportunity": opportunity, "match": match})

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
        team = repo.team(context, pursuit["team_id"]) if pursuit.get("team_id") else None
        return page(request, "pursuit.html", {"pursuit": pursuit, "team": team, "field_mode": True})

    @app.get("/admin", response_class=HTMLResponse)
    def admin(request: Request):
        require_admin(request)
        stats = {
            "users": db.one("SELECT COUNT(*) count FROM users")["count"],
            "opportunities": db.one("SELECT COUNT(*) count FROM opportunities")["count"],
            "audit_events": db.one("SELECT COUNT(*) count FROM audit_events")["count"],
        }
        sources = [dict(row) for row in db.all("SELECT * FROM source_runs ORDER BY started_at DESC")]
        users = [dict(row) for row in db.all("SELECT id,email,display_name,role,active,created_at FROM users ORDER BY display_name")]
        return page(request, "admin.html", {"stats": stats, "sources": sources, "users": users})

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

    @app.post("/api/teams")
    def api_team(request: Request, payload: TeamPayload):
        context = require_user(request)
        verify_csrf(request, context)
        opportunity = repo.opportunity(payload.opportunity_id)
        if not opportunity:
            raise HTTPException(404, "Opportunity not found")
        team_id = repo.create_team(context, opportunity.id, payload.name, payload.member_profile_ids)
        primary = repo.organization_profile(context["organization_id"])
        members = [profile for profile_id in payload.member_profile_ids if (profile := repo.profile(profile_id))]
        combined = engine.evaluate(opportunity, merge_profiles(primary, members))
        combined.model_version = "deterministic-combined-team"
        repo.save_evaluation(context["organization_id"], combined)
        gaps = [gap.capability for gap in combined.capability_gaps if gap.status == "missing"]
        pursuit_id = repo.create_or_get_pursuit(context, opportunity.id, team_id, combined.id, gaps)
        return {"ok": True, "team_id": team_id, "combined_fit": combined.fit_score, "remaining_gaps": gaps, "pursuit_url": f"/pursuits/{pursuit_id}"}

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
