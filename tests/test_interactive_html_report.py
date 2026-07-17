from __future__ import annotations

from app.reporting.html_report import render_html_report


def _row(recommendation: str, title: str, *, is_new=False, is_changed=False):
    changes = []
    if is_new:
        changes = [{"change_type": "new_opportunity", "summary": "New opportunity detected"}]
    elif is_changed:
        changes = [{"change_type": "changed_deadline", "summary": "Deadline changed"}]
    return {
        "title": title,
        "agency": "Agency",
        "notice_type": "Solicitation",
        "overall_score": 50,
        "recommendation": recommendation,
        "pursuit_model": "Manual Review",
        "posted_date": "2026-07-17",
        "response_deadline": "2026-08-01",
        "naics": "541511",
        "psc": "DA01",
        "set_aside": "Small Business",
        "capability_lane": "software",
        "eligibility_status": "eligible_small_business",
        "matched_capabilities": ["workflow automation"],
        "reasons": ["Capability match."],
        "risks": [],
        "blockers": [],
        "changes": changes,
        "is_new": is_new,
        "is_changed": is_changed,
        "sam_link": "https://sam.gov/opp/test",
        "next_action": "Review package.",
    }


def _context():
    rows = [
        _row("PURSUE", "Prime", is_new=True),
        _row("REVIEW", "Review"),
        _row("PARTNER", "Partner"),
        _row("TEAM", "Team"),
        _row("WATCH", "Watch", is_changed=True),
        _row("IGNORE", "Ignore"),
        _row("NON-CORE", "Non-core"),
        _row("DISQUALIFIED", "Disqualified"),
    ]
    return {
        "summary": {
            "status": "success",
            "duration_seconds": 1,
            "request_count": 1,
            "total_opportunities": len(rows),
            "new_count": 1,
            "changed_count": 1,
            "high_priority_count": 1,
            "review_count": 1,
            "teaming_count": 2,
            "skipped_count": 3,
        },
        "failed_queries": [],
        "errors": [],
        "opportunities": rows,
    }


def test_metric_cards_render_as_buttons_with_expected_filters():
    html = render_html_report(_context())
    expected_filters = [
        "all",
        "new",
        "changed",
        "pursue",
        "review",
        "partner",
        "team",
        "watch",
        "non-core",
        "disqualified",
        "actionable",
        "market-intelligence",
        "ignored-disqualified",
    ]
    for filter_key in expected_filters:
        assert f'data-filter="{filter_key}"' in html
    assert '<button type="button" class="metric filter-button"' in html
    assert '<div class="metric"' not in html
    assert 'aria-pressed="false"' in html


def test_opportunity_cards_have_normalized_filter_attributes():
    html = render_html_report(_context())
    assert 'data-recommendation="pursue"' in html
    assert 'data-recommendation="review"' in html
    assert 'data-recommendation="partner"' in html
    assert 'data-recommendation="team"' in html
    assert 'data-recommendation="watch"' in html
    assert 'data-recommendation="ignore"' in html
    assert 'data-recommendation="non-core"' in html
    assert 'data-recommendation="disqualified"' in html
    assert 'data-bucket="prime-ready"' in html
    assert 'data-bucket="partner"' in html
    assert 'data-bucket="team"' in html
    assert 'data-bucket="market-intelligence"' in html
    assert 'data-bucket="non-core"' in html
    assert 'data-bucket="disqualified"' in html


def test_new_and_changed_filters_use_boolean_metadata():
    html = render_html_report(_context())
    assert 'data-is-new="true"' in html
    assert 'data-is-new="false"' in html
    assert 'data-is-changed="true"' in html
    assert 'data-is-changed="false"' in html
    assert 'card.dataset.isNew === "true"' in html
    assert 'card.dataset.isChanged === "true"' in html


def test_recommendation_filters_map_to_correct_categories():
    html = render_html_report(_context())
    assert '["pursue", "review", "partner", "team"]' in html
    assert '["ignore", "non-core", "disqualified", "skip"]' in html
    assert 'card.dataset.bucket === "non-core"' in html
    assert 'card.dataset.recommendation === "watch"' in html


def test_standalone_report_has_empty_state_hash_support_and_no_external_js():
    html = render_html_report(_context())
    assert '<p id="empty-state" class="empty" hidden>' in html
    assert "window.location.hash" in html
    assert "HASH_TO_FILTER" in html
    assert "window.history.replaceState" in html
    assert "<script src=" not in html
    assert "document.querySelectorAll" in html


def test_report_remains_readable_without_javascript():
    html = render_html_report(_context())
    first_article = html.index("<article")
    script = html.index("<script>")
    assert first_article < script
    assert '<article class="opp pursue"' in html
    assert '<article class="opp disqualified"' in html
    assert '<article class="opp pursue" hidden' not in html
