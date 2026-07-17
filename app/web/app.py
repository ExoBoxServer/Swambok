from __future__ import annotations

import json
import secrets
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .. import APP_NAME, APP_VERSION
from ..config import Settings, load_settings
from ..database import Database
from ..services.watchlist_service import WATCH_STATES, WatchlistService

security = HTTPBasic(auto_error=False)


def _json_load(value: str, default):
    try:
        return json.loads(value or "")
    except Exception:
        return default


def _row_dict(row):
    if row is None:
        return None
    return dict(row)


def create_app(settings: Optional[Settings] = None) -> FastAPI:
    settings = settings or load_settings()
    db = Database(settings.database_path)
    db.initialize()
    templates = Jinja2Templates(directory=str(settings.root / "app" / "web" / "templates"))
    templates.env.filters["from_json"] = lambda value: _json_load(value, [])
    templates.env.filters["from_json_obj"] = lambda value: _json_load(value, {})

    app = FastAPI(title=APP_NAME, version=APP_VERSION)
    app.mount("/static", StaticFiles(directory=str(settings.root / "app" / "web" / "static")), name="static")

    def auth(credentials: Optional[HTTPBasicCredentials] = Depends(security)) -> None:
        if not settings.dashboard_auth_enabled:
            return
        if credentials is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, headers={"WWW-Authenticate": "Basic"})
        user_ok = secrets.compare_digest(credentials.username, settings.dashboard_admin_username)
        password_ok = secrets.compare_digest(credentials.password, settings.dashboard_admin_password)
        if not (user_ok and password_ok):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, headers={"WWW-Authenticate": "Basic"})

    def context(request: Request, **extra):
        latest = db.latest_scan()
        base = {
            "request": request,
            "app_name": APP_NAME,
            "version": APP_VERSION,
            "latest_scan": latest,
            "nav": [
                ("Overview", "/"),
                ("Opportunities", "/opportunities"),
                ("Watchlist", "/watchlist"),
                ("Changes", "/changes"),
                ("Scan History", "/scans"),
                ("Reports", "/reports"),
                ("Market Intelligence", "/market"),
                ("System Health", "/health"),
                ("Configuration Status", "/configuration"),
            ],
        }
        base.update(extra)
        return base

    @app.get("/healthz")
    def healthz():
        health = db.health()
        return {"status": "ok", **health}

    @app.get("/", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def overview(request: Request):
        opportunities = db.list_opportunities({}, limit=8)
        changes = db.list_changes(8)
        latest_success = db.latest_successful_scan()
        return templates.TemplateResponse(
            "overview.html",
            context(request, opportunities=opportunities, changes=changes, latest_success=latest_success),
        )

    @app.get("/opportunities", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def opportunities(
        request: Request,
        q: str = "",
        recommendation: str = "",
        lane: str = "",
        naics: str = "",
        agency: str = "",
        min_score: str = "",
        watched: str = "",
        active: str = "",
        page: int = 1,
    ):
        page = max(1, page)
        filters = {
            "q": q,
            "recommendation": recommendation,
            "lane": lane,
            "naics": naics,
            "agency": agency,
            "min_score": min_score,
            "watched": watched,
            "active": active,
        }
        rows = db.list_opportunities(filters, limit=50, offset=(page - 1) * 50)
        return templates.TemplateResponse("opportunities.html", context(request, opportunities=rows, filters=filters, page=page))

    @app.get("/opportunities/{opportunity_id}", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def opportunity_detail(request: Request, opportunity_id: int):
        detail = db.get_opportunity_detail(opportunity_id)
        if detail is None:
            raise HTTPException(status_code=404, detail="Opportunity not found")
        changes = [row for row in db.list_changes(300) if int(row["opportunity_id"]) == opportunity_id]
        return templates.TemplateResponse(
            "opportunity_detail.html",
            context(request, opportunity=detail, changes=changes, watch_states=WATCH_STATES),
        )

    @app.post("/opportunities/{opportunity_id}/watchlist", dependencies=[Depends(auth)])
    async def update_watchlist(request: Request, opportunity_id: int):
        form = await request.form()
        WatchlistService(db).update(opportunity_id, {key: str(value) for key, value in form.items()})
        return RedirectResponse(f"/opportunities/{opportunity_id}", status_code=303)

    @app.get("/watchlist", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def watchlist(request: Request):
        return templates.TemplateResponse("watchlist.html", context(request, watchlist=db.list_watchlist()))

    @app.get("/changes", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def changes(request: Request):
        return templates.TemplateResponse("changes.html", context(request, changes=db.list_changes(200)))

    @app.get("/scans", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def scans(request: Request):
        return templates.TemplateResponse("scans.html", context(request, scans=db.list_scan_runs(100)))

    @app.get("/reports", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def reports(request: Request):
        return templates.TemplateResponse("reports.html", context(request, reports=db.list_reports(200)))

    @app.get("/reports/{report_id}", dependencies=[Depends(auth)])
    def report_file(report_id: int):
        report = db.get_report(report_id)
        if report is None:
            raise HTTPException(status_code=404, detail="Report not found")
        path = Path(report["path"]).resolve()
        reports_root = settings.reports_dir.resolve()
        if reports_root not in path.parents and path != reports_root:
            raise HTTPException(status_code=403, detail="Report path is outside the report archive")
        if not path.exists():
            raise HTTPException(status_code=404, detail="Report file missing")
        return FileResponse(path)

    @app.get("/market", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def market(request: Request):
        return templates.TemplateResponse("market.html", context(request, stats=db.market_stats()))

    @app.get("/health", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def health(request: Request):
        return templates.TemplateResponse("health.html", context(request, health=db.health(), settings=settings.safe_status()))

    @app.get("/configuration", response_class=HTMLResponse, dependencies=[Depends(auth)])
    def configuration(request: Request):
        return templates.TemplateResponse("configuration.html", context(request, settings=settings.safe_status()))

    return app
