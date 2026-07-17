from __future__ import annotations

from tests_swambok.conftest import login_as


def test_health_and_security_headers(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["mode"] == "demo"
    assert "script-src 'self'" in response.headers["content-security-policy"]
    assert response.headers["x-frame-options"] == "DENY"


def test_protected_page_redirects_to_login(client):
    response = client.get("/pursuits", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"].startswith("/login")


def test_login_renders_actual_product_not_marketing_shell(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert "Sign in to Swambok" in response.text
    assert "Enter as business owner" in response.text
    assert "not affiliated with" not in response.text


def test_core_product_pages_render(logged_client):
    client, _ = logged_client
    paths_and_markers = {
        "/": "Opportunity command center",
        "/opportunities": "Discover opportunities",
        "/deck": "Decision deck",
        "/marketplace": "Collaborator marketplace",
        "/connections": "Connection requests",
        "/pursuits": "Pursuit workspaces",
    }
    for path, marker in paths_and_markers.items():
        response = client.get(path)
        assert response.status_code == 200
        assert marker in response.text


def test_deck_has_all_actions_and_keyboard_accessibility(logged_client, sw_settings):
    client, _ = logged_client
    page = client.get("/deck")
    for action in ["PASS", "SAVE", "REVIEW", "PURSUE", "TEAM_UP"]:
        assert f'data-decision="{action}"' in page.text
    assert "keyboard-hint" in page.text
    script = (sw_settings.root / "swambok" / "static" / "swambok.js").read_text()
    assert '"1": "PASS"' in script
    assert '"5": "TEAM_UP"' in script
    assert "button.disabled = true" in script


def test_detail_displays_explainability_and_gap_analysis(logged_client):
    client, _ = logged_client
    response = client.get("/opportunities/sam-zero-trust-modernization")
    assert response.status_code == 200
    for marker in ["Fit score", "Confidence", "Why it fits", "What could stop it", "What still needs evidence", "Current coverage and gaps", "Zero Trust engineering", "Auditable explanation"]:
        assert marker in response.text
    assert "Sentinel Ridge Security" in response.text
    assert "Fixture-backed" in response.text


def test_filter_empty_and_error_states_remain_readable(logged_client):
    client, _ = logged_client
    empty = client.get("/opportunities?keyword=no-such-opportunity-xyz")
    assert "No opportunities match" in empty.text
    error = client.get("/opportunities/not-real")
    assert error.status_code == 404
    assert "Opportunity not found" in error.text


def test_csrf_blocks_mutation(logged_client):
    client, _ = logged_client
    response = client.post("/api/decisions", json={"opportunity_id": "sam-hardware-fleet", "action": "PASS", "context": {}})
    assert response.status_code == 403
    assert response.json()["error"] == "CSRF validation failed"


def test_admin_access_control(client):
    login_as(client, "owner")
    assert client.get("/admin").status_code == 403
    client.cookies.clear()
    login_as(client, "admin")
    page = client.get("/admin")
    assert page.status_code == 200
    assert "fixture-catalog" in page.text
    assert "FIXTURE" in page.text


def test_independent_professional_can_manage_own_profile(client, sw_db):
    response = client.post("/demo-login/developer", follow_redirects=False)
    assert response.status_code == 303
    client.cookies.update(response.cookies)
    landing = client.get("/", follow_redirects=False)
    assert landing.status_code == 303
    assert landing.headers["location"] == "/my-profile"
    page = client.get("/my-profile")
    assert page.status_code == 200
    assert "Independent professional profile" in page.text
    import re
    csrf = re.search(r'name="csrf-token" content="([^"]+)"', page.text).group(1)
    result = client.post("/api/my-profile", json={
        "display_name": "Jordan Lee",
        "description": "Independent cloud and security engineer",
        "location": "Chicago, IL",
        "availability": "20 hours/week",
        "clearance": "Public Trust eligible",
        "capabilities": ["Cloud security", "Zero Trust engineering"],
        "technologies": ["AWS", "Python"],
        "certifications": ["Security+"],
        "collaboration_preferences": ["Opportunity-specific teams"],
        "service_area": ["Remote"],
        "naics": ["541512"],
        "psc": ["DA10"],
        "remote_delivery": True,
    }, headers={"X-CSRF-Token": csrf})
    assert result.status_code == 200
    row = sw_db.one("SELECT public_summary_json FROM profiles WHERE user_id='user-developer'")
    assert "Zero Trust engineering" in row["public_summary_json"]
    assert sw_db.one("SELECT id FROM audit_events WHERE action='profile.changed'") is not None


def test_admin_can_moderate_user_but_not_self(client, sw_db):
    csrf = login_as(client, "admin")
    headers = {"X-CSRF-Token": csrf}
    result = client.post("/api/admin/users/user-developer/active", json={"status": "inactive"}, headers=headers)
    assert result.status_code == 200
    assert sw_db.one("SELECT active FROM users WHERE id='user-developer'")["active"] == 0
    invalid = client.post("/api/admin/users/user-partner/active", json={"status": "paused"}, headers=headers)
    assert invalid.status_code == 400
    own = client.post("/api/admin/users/user-admin/active", json={"status": "inactive"}, headers=headers)
    assert own.status_code == 400
    assert sw_db.one("SELECT id FROM audit_events WHERE action='user.moderated'") is not None


def test_full_deterministic_demo_journey(logged_client, sw_db):
    client, headers = logged_client

    pass_result = client.post("/api/decisions", json={"opportunity_id": "sam-hardware-fleet", "action": "PASS", "context": {"surface": "e2e"}}, headers=headers)
    save_result = client.post("/api/decisions", json={"opportunity_id": "grant-ai-workforce", "action": "SAVE", "context": {"surface": "e2e"}}, headers=headers)
    team_result = client.post("/api/decisions", json={"opportunity_id": "sam-zero-trust-modernization", "action": "TEAM_UP", "context": {"surface": "e2e"}}, headers=headers)
    assert [pass_result.status_code, save_result.status_code, team_result.status_code] == [200, 200, 200]
    assert team_result.json()["team_url"].endswith("#team")

    detail = client.get("/opportunities/sam-zero-trust-modernization")
    assert "88" in detail.text
    assert "Zero Trust engineering" in detail.text

    connection = client.post("/api/connections", json={
        "target_profile_id": "profile-sentinel",
        "opportunity_id": "sam-zero-trust-modernization",
        "message": "Please join this opportunity-specific pursuit.",
        "requested_role": "Security lead",
        "capabilities_sought": ["Zero Trust engineering", "FedRAMP authorization experience"],
    }, headers=headers)
    assert connection.status_code == 200
    request_id = connection.json()["request_id"]
    assert client.post(f"/api/connections/{request_id}/demo-accept", json={}, headers=headers).status_code == 200

    team = client.post("/api/teams", json={
        "opportunity_id": "sam-zero-trust-modernization",
        "name": "Zero Trust modernization pursuit team",
        "member_profile_ids": ["profile-sentinel"],
    }, headers=headers)
    assert team.status_code == 200
    assert team.json()["combined_fit"] > 88
    assert team.json()["remaining_gaps"] == []

    pursuit_url = team.json()["pursuit_url"]
    pursuit_page = client.get(pursuit_url)
    assert pursuit_page.status_code == 200
    assert "Sentinel Ridge Security" in pursuit_page.text
    assert "Human go / no-go" in pursuit_page.text
    pursuit_id = pursuit_url.rsplit("/", 1)[-1]

    status = client.post(f"/api/pursuits/{pursuit_id}/status", json={"status": "go"}, headers=headers)
    assert status.status_code == 200
    assert sw_db.one("SELECT status FROM pursuits WHERE id=?", (pursuit_id,))["status"] == "go"
    actions = [row["action"] for row in sw_db.all("SELECT action FROM audit_events ORDER BY created_at")]
    for action in ["decision.recorded", "connection.requested", "connection.responded", "team.created", "pursuit.created", "pursuit.status_changed"]:
        assert action in actions


def test_cross_tenant_pursuit_idor_is_denied(client, sw_db, sw_settings):
    from swambok.repository import Repository

    repo = Repository(sw_db, sw_settings)
    owner = {"organization_id": "org-northstar", "user_id": "user-owner"}
    evaluation = repo.latest_evaluation("org-northstar", "sam-civic-data-platform")
    pursuit_id = repo.create_or_get_pursuit(owner, "sam-civic-data-platform", None, evaluation.id, [])
    login_as(client, "partner")
    response = client.get(f"/pursuits/{pursuit_id}")
    assert response.status_code == 404
    assert "Pursuit not found" in response.text
