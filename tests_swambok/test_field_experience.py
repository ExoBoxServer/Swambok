from __future__ import annotations

from datetime import date

from swambok.field import build_field_nodes, select_field_signal
from tests_swambok.conftest import login_as


def test_field_layout_is_deterministic_and_fit_controls_distance(sw_db, sw_settings):
    from swambok.repository import Repository

    repo = Repository(sw_db, sw_settings)
    items = repo.list_opportunities("org-northstar")
    first = build_field_nodes(items, today=date(2026, 7, 17))
    second = build_field_nodes(list(reversed(items)), today=date(2026, 7, 17))
    projection = lambda nodes: [(node["opportunity"].id, node["x"], node["y"], node["distance"], node["state"]) for node in nodes]
    assert projection(first) == projection(second)
    by_id = {node["opportunity"].id: node for node in first}
    assert by_id["sam-civic-data-platform"]["distance"] < by_id["sam-hardware-fleet"]["distance"]
    assert {node["proximity"] for node in first} <= {"near", "mid", "far"}
    assert select_field_signal(first)["opportunity"].id == "sam-zero-trust-modernization"


def test_opportunity_field_renders_semantic_nodes_and_fallback(logged_client):
    client, _ = logged_client
    page = client.get("/")
    assert page.status_code == 200
    assert 'data-opportunity-field' in page.text
    assert page.text.count("data-field-node") == 8
    assert "Field center: Northstar Codeworks" in page.text
    assert "Complete opportunity index" in page.text
    assert "Distance orders fit" in page.text
    assert 'role="application"' in page.text
    assert "style=" not in page.text
    assert "field-position-" in page.text and "proximity-" in page.text


def test_field_exposes_anatomy_fractures_evidence_and_bridge(logged_client):
    client, _ = logged_client
    page = client.get("/")
    for marker in [
        "Alignment path", "Fracture path", "Evidence layer", "Human action",
        "Zero Trust engineering", "FedRAMP authorization experience",
        "Bridge candidates", "Sentinel Ridge Security", "No capability gap remains",
    ]:
        assert marker in page.text
    for action in ["PASS", "SAVE", "REVIEW", "PURSUE", "TEAM_UP"]:
        assert f'data-decision="{action}" data-field-decision' in page.text
    assert page.text.count('data-field-decision data-opportunity-id=') == 40
    assert page.text.count('aria-pressed="false"') >= 40
    assert 'data-field-request-match' in page.text
    assert 'data-create-team' in page.text


def test_field_keyboard_reduced_motion_and_responsive_contract(sw_settings):
    script = (sw_settings.root / "swambok" / "static" / "swambok.js").read_text()
    styles = (sw_settings.root / "swambok" / "static" / "swambok.css").read_text()
    assert "focusFieldNode" in script
    assert '"ArrowRight"' in script and '"ArrowLeft"' in script
    assert 'event.key === "Escape"' in script
    assert 'window.matchMedia("(prefers-reduced-motion: reduce)")' in script
    assert "@media (prefers-reduced-motion: reduce)" in styles
    assert "@media (max-width: 560px)" in styles
    assert ".opportunity-field.is-enhanced .field-fallback" in styles


def test_pursuit_space_renders_after_team_formation(client, sw_db, sw_settings):
    from swambok.repository import Repository

    csrf = login_as(client, "owner")
    repo = Repository(sw_db, sw_settings)
    context = {"organization_id": "org-northstar", "user_id": "user-owner"}
    request_id = repo.create_connection_request(
        context,
        "profile-sentinel",
        "sam-zero-trust-modernization",
        "Join this pursuit as the security lead.",
        "Security lead",
        ["Zero Trust engineering"],
    )
    repo.respond_connection(
        {"organization_id": "org-sentinel", "user_id": "user-partner"},
        request_id,
        "accepted",
    )
    team_id = repo.create_team(context, "sam-zero-trust-modernization", "Zero Trust pursuit team", ["profile-sentinel"])
    evaluation = repo.latest_evaluation("org-northstar", "sam-zero-trust-modernization")
    pursuit_id = repo.create_or_get_pursuit(context, "sam-zero-trust-modernization", team_id, evaluation.id, [])
    page = client.get(f"/pursuits/{pursuit_id}")
    assert page.status_code == 200
    for marker in ["Pursuit Space", "persistent mission", "Team structure", "Capability integrity", "Human go / no-go", "AI organizes the pursuit. A person commits it.", "Decision timeline"]:
        assert marker in page.text
    assert "Sentinel Ridge Security" in page.text
    assert 'aria-pressed="true">undecided' in page.text
    assert 'aria-label="Reviewer confirmed for Cloud architecture"' in page.text
    response = client.post(f"/api/pursuits/{pursuit_id}/status", json={"status": "go"}, headers={"X-CSRF-Token": csrf})
    assert response.status_code == 200
