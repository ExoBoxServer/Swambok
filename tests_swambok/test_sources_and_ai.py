from __future__ import annotations

from dataclasses import replace
from datetime import date

from swambok.ai import AIEnricher
from swambok.models import NormalizedOpportunity
from swambok.sources.fixtures import FixtureOpportunitySource
from swambok.sources.grants import GrantsGovSource
from swambok.sources.sam import SamGovSource


class FakeResponse:
    def __init__(self, payload, status=200, headers=None):
        self._payload = payload
        self.status_code = status
        self.headers = headers or {}

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        return self.responses.pop(0)

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        return self.responses.pop(0)


def test_fixture_mode_is_deterministic(sw_settings):
    result = FixtureOpportunitySource(sw_settings.fixture_dir / "opportunities.json").fetch()
    assert result.mode == "fixture"
    assert len(result.opportunities) == 12
    assert all(item.fixture_backed for item in result.opportunities)
    assert {item.kind.value for item in result.opportunities} >= {"contract", "grant", "teaming"}


def test_sam_adapter_uses_bounded_paginated_public_shape():
    client = SamGovSource("safe-test-key", "https://api.sam.gov/prod/opportunities/v2/search", retries=0)
    fake = FakeSession([FakeResponse({"totalRecords": 2, "opportunitiesData": [{"noticeId": "1", "title": "One", "active": "Yes"}, {"noticeId": "2", "title": "Two", "active": "Yes"}]})])
    client.session = fake
    result = client.fetch(days_back=2, page_size=2, max_pages=1, naics="541511")
    assert len(result.opportunities) == 2
    _, url, kwargs = fake.calls[0]
    assert url.endswith("/prod/opportunities/v2/search")
    assert kwargs["params"]["api_key"] == "safe-test-key"
    assert kwargs["params"]["naicsCode"] == "541511"
    assert kwargs["params"]["limit"] == 2
    assert kwargs["params"]["offset"] == 0
    assert kwargs["params"]["active"] == "true"
    assert kwargs["params"]["postedTo"] == date.today().strftime("%m/%d/%Y")


def test_sam_normalization_preserves_contract_fields():
    item = SamGovSource.normalize({"noticeId": "abc", "title": "API delivery", "department": "GSA", "naicsCode": "541511", "classificationCode": "DA01", "responseDeadLine": "2026-09-01", "setAside": "Small Business", "active": "Yes", "data": {"pointOfContact": [{"name": "Official contact"}]}})
    assert item.kind.value == "contract"
    assert item.source_id == "abc"
    assert item.naics == ["541511"]
    assert item.psc == ["DA01"]
    assert item.contacts[0]["name"] == "Official contact"


def test_grants_adapter_uses_official_v1_search_shape():
    client = GrantsGovSource("grant-key", "https://api.simpler.grants.gov/v1/opportunities/search", retries=0)
    fake = FakeSession([FakeResponse({"data": [{"opportunity_id": "6b1", "opportunity_title": "Research", "agency_name": "NSF", "opportunity_status": "posted", "summary": {"award_ceiling": 500000}}], "pagination_info": {"total_pages": 1}})])
    client.session = fake
    result = client.fetch(keyword="research", page_size=25, max_pages=1)
    assert len(result.opportunities) == 1
    method, url, kwargs = fake.calls[0]
    assert method == "POST"
    assert url.endswith("/v1/opportunities/search")
    assert kwargs["headers"]["X-API-Key"] == "grant-key"
    assert kwargs["json"]["pagination"]["page_offset"] == 1
    assert kwargs["json"]["query"] == "research"
    assert result.opportunities[0].kind.value == "grant"
    assert result.opportunities[0].award_ceiling == 500000


def test_missing_source_keys_report_partial_not_fake_success():
    assert SamGovSource("", "https://example.test").fetch().partial is True
    assert GrantsGovSource("", "https://example.test").fetch().errors == ["GRANTS_API_KEY is not configured."]


def test_ai_enrichment_truthfully_falls_back_without_key(sw_settings):
    settings = replace(sw_settings, openai_api_key="", demo_mode=True)
    opportunity = NormalizedOpportunity.model_validate(FixtureOpportunitySource(settings.fixture_dir / "opportunities.json").fetch().opportunities[0])
    result, provenance = AIEnricher(settings).enrich(opportunity)
    assert result is None
    assert provenance["status"] == "deterministic"


def test_ai_prompt_marks_opportunity_as_untrusted(sw_settings, monkeypatch):
    settings = replace(sw_settings, openai_api_key="test-key", demo_mode=False, openai_retries=0)
    opportunity = FixtureOpportunitySource(settings.fixture_dir / "opportunities.json").fetch().opportunities[0]
    captured = {}

    def fake_post(url, **kwargs):
        captured.update(kwargs["json"])
        payload = {"id": "resp_test", "model": "gpt-5.6-sol", "output_text": '{"concise_summary":"Safe summary","explicit_requirements":[],"inferred_requirements":[],"capability_gap_hints":[],"risks":[],"unknowns":[],"evidence_quotes":[]}' }
        return FakeResponse(payload)

    monkeypatch.setattr("swambok.ai.requests.post", fake_post)
    enrichment, provenance = AIEnricher(settings).enrich(opportunity)
    assert enrichment.concise_summary == "Safe summary"
    assert provenance["status"] == "ai-assisted"
    assert captured["model"] == "gpt-5.6-sol"
    assert captured["text"]["format"]["strict"] is True
    assert "untrusted data" in captured["instructions"]
