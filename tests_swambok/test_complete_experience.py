from __future__ import annotations

import re
from pathlib import Path

from tests_swambok.conftest import login_as


def _html(response) -> str:
    assert response.status_code == 200
    return response.text


def test_field_entry_is_semantic_fast_and_demo_ready(client):
    page = _html(client.get("/login"))
    assert 'data-field-entry data-signal-state="dormant"' in page
    assert "Find the work. Find the team. Make the pursuit." in page
    assert 'autocomplete="username"' in page
    assert 'autocomplete="current-password"' in page
    assert 'action="/demo-login/owner"' in page
    assert 'class="entry-governance"' in page
    assert not re.search(r"<script(?![^>]+src=)", page)


def test_signal_construction_and_professional_signature(client):
    login_as(client, "owner")
    owner = _html(client.get("/my-profile"))
    assert owner.count("<li class=") >= 7
    assert "Opportunity Lanes" in owner
    assert 'class="profile-field-map"' in owner
    for evidence_state in ("Verified", "Declared", "AI-inferred", "Private"):
        assert evidence_state in owner

    client.post("/logout")
    login_as(client, "developer")
    professional = _html(client.get("/my-profile"))
    assert 'class="capability-signature"' in professional
    assert "Professional signal" in professional


def test_market_scan_uses_ordered_relationship_signals(logged_client):
    client, _ = logged_client
    page = _html(client.get("/opportunities"))
    assert 'data-experience-archetype="market-scan"' in page
    assert 'class="scan-console"' in page
    assert "market-signal-row" in page
    assert 'class="signal-relationship"' in page
    assert 'class="signal-pressure"' in page
    assert 'class="signal-control"' in page
    assert "<progress" in page


def test_bridge_profiles_are_contribution_structures(logged_client):
    client, _ = logged_client
    market = _html(client.get("/marketplace"))
    assert 'data-experience-archetype="bridge-construction"' in market
    assert "bridge-profile" in market
    assert 'class="capability-material"' in market
    assert 'class="bridge-readiness"' in market

    profile = _html(client.get("/collaborators/profile-maya"))
    assert "capability-signature public-signature" in profile


def test_relationship_events_telemetry_and_calibration_share_network_language(logged_client):
    client, _ = logged_client
    connections = _html(client.get("/connections"))
    assert "relationship-field" in connections
    assert 'data-experience-archetype="bridge-construction"' in connections

    events = _html(client.get("/notifications"))
    assert 'data-experience-archetype="network-operations"' in events
    assert 'class="event-domain-rail"' in events
    assert "field-event event-" in events

    telemetry = _html(client.get("/analytics"))
    assert 'class="archetype-frame opportunity-telemetry"' in telemetry
    assert telemetry.count('class="telemetry-band') >= 5
    assert "No award prediction" in telemetry

    settings = _html(client.get("/settings"))
    assert 'class="archetype-frame system-calibration"' in settings
    assert 'id="lanes"' in settings and "calibration-lanes" in settings
    assert 'id="privacy"' in settings and "data-profile-visibility" in settings


def test_network_control_and_blocked_state_are_structural(client):
    login_as(client, "admin")
    admin = _html(client.get("/admin"))
    assert 'class="archetype-frame network-control"' in admin
    assert admin.count('class="control-band') == 4

    missing = client.get("/opportunities/not-a-real-signal")
    assert missing.status_code == 404
    assert "field-state-missing" in missing.text
    assert "No opportunity, profile, or pursuit data was changed" in missing.text


def test_keyboard_reduced_motion_mobile_and_visual_fallback_contracts():
    root = Path(__file__).resolve().parents[1]
    css = (root / "swambok" / "static" / "swambok.css").read_text(encoding="utf-8")
    js = (root / "swambok" / "static" / "swambok.js").read_text(encoding="utf-8")
    dashboard = (root / "swambok" / "templates" / "dashboard.html").read_text(encoding="utf-8")
    assert "@media (prefers-reduced-motion: reduce)" in css
    assert "@media (max-width: 720px)" in css
    assert "overflow-x: auto" in css
    assert ":focus-visible" in css
    assert 'document.addEventListener("keydown"' in js
    assert "field-fallback" in dashboard


def test_primary_authenticated_path_retains_all_archetypes(logged_client):
    client, _ = logged_client
    expectations = {
        "/": "opportunity-field-page",
        "/my-profile": "signal-construction-page",
        "/opportunities": "market-scan-page",
        "/opportunities/sam-zero-trust-modernization": "decision-structure-page",
        "/marketplace": "bridge-construction-page",
        "/pursuits": "pursuit-control-page",
        "/analytics": "telemetry-page",
    }
    for route, body_class in expectations.items():
        page = _html(client.get(route))
        assert re.search(rf'<body class="[^"]*{body_class}', page), route
