from __future__ import annotations

import re
from pathlib import Path

from tests_swambok.conftest import login_as


def _page(client, path: str) -> str:
    response = client.get(path)
    assert response.status_code == 200
    return response.text


def test_unauthenticated_header_preserves_product_continuity(client):
    page = _page(client, "/login")
    assert page.count("data-global-header") == 1
    assert 'class="identity-ribbon"' in page
    assert 'class="operating-ribbon"' in page
    assert "Opportunity operating system" in page
    assert "Deterministic demonstration" in page
    for label in ("Discover", "Decide", "Team", "Pursue"):
        assert f">{label}<" in page
    assert "<aside" not in page
    assert "sidebar" not in page


def test_authenticated_header_exposes_workflow_and_active_route(client):
    login_as(client, "owner")
    page = _page(client, "/marketplace")
    for href, label in (
        ('/', "Opportunity Field"),
        ('/opportunities', "Discover"),
        ('/deck', "Decision Deck"),
        ('/marketplace', "Collaborators"),
        ('/connections', "Connections"),
        ('/pursuits', "Pursuits"),
    ):
        assert f'href="{href}"' in page and label in page
    assert re.search(r'href="/marketplace" aria-current="page"', page)
    assert page.count("data-global-header") == 1
    assert "<aside" not in page


def test_header_carries_organization_lane_environment_events_and_account(client):
    login_as(client, "owner")
    page = _page(client, "/")
    assert "Northstar Codeworks" in page
    assert 'class="ribbon-organization"' in page
    assert page.count("data-lane-select") >= 4
    assert 'aria-pressed="true" aria-label="Use Contracts lane"' in page
    assert "Deterministic demo" in page
    assert re.search(r'aria-label="Notifications, \d+ unread"', page)
    assert 'class="account-menu"' in page
    assert 'action="/logout"' in page and "Sign out" in page


def test_secondary_navigation_is_role_gated(client):
    login_as(client, "owner")
    owner = _page(client, "/settings")
    for href in ("/notifications", "/command", "/analytics", "/settings"):
        assert f'href="{href}"' in owner
    assert 'href="/admin"' not in owner
    assert 'class="more-navigation has-current"' in owner

    client.post("/logout")
    login_as(client, "admin")
    admin = _page(client, "/admin")
    assert 'href="/admin" aria-current="page"' in admin
    assert "Administration" in admin


def test_professional_navigation_hides_organization_workflows(client):
    login_as(client, "developer")
    page = _page(client, "/my-profile")
    assert 'href="/marketplace"' in page
    assert 'href="/opportunities"' not in page
    assert "data-organization-select" not in page
    assert "data-lane-select" not in page
    assert "Capability Signature" in page


def test_representative_routes_share_header_and_never_render_sidebar(client):
    login_as(client, "owner")
    routes = ["/", "/my-profile", "/command", "/deck", "/marketplace", "/connections", "/pursuits", "/analytics", "/settings"]
    for route in routes:
        page = _page(client, route)
        assert page.count("data-global-header") == 1, route
        assert 'class="sidebar' not in page, route


def test_navigation_responsive_keyboard_and_focus_contracts():
    root = Path(__file__).resolve().parents[1]
    css = (root / "swambok" / "static" / "swambok.css").read_text(encoding="utf-8")
    header = (root / "swambok" / "templates" / "app_header.html").read_text(encoding="utf-8")
    script = (root / "swambok" / "static" / "swambok.js").read_text(encoding="utf-8")
    assert ".global-header { position: sticky" in css
    assert "@media (max-width: 760px)" in css
    assert ".primary-navigation" in css and "overflow-x: auto" in css
    assert "button:focus-visible" in css and "a:focus-visible" in css
    assert "<details" in header and "<summary" in header
    assert 'aria-label="Primary operating areas"' in header
    assert 'aria-label="Opportunity Lane switcher"' in header
    assert "activeNavigationItem.offsetLeft" in script
    assert "primaryNavigation.scrollLeft" in script
