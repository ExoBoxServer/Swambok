from datetime import datetime, timedelta
from dataclasses import replace

import pytest
import requests

from app.sources.sam_gov import (
    DIAG_AUTH,
    DIAG_ENDPOINT,
    DIAG_OK,
    DIAG_QUERY,
    DIAG_SERVICE,
    SamGovClient,
    SamQueryError,
    classify_response,
)


class FakeElapsed:
    def total_seconds(self):
        return 0.123


class FakeResponse:
    def __init__(self, status_code, payload=None, headers=None, text=None, content=None, json_error=None):
        self.status_code = status_code
        self._payload = payload
        self.headers = headers or {}
        self.elapsed = FakeElapsed()
        self._json_error = json_error
        if content is not None:
            self.content = content
            self.text = content.decode("utf-8", "replace")
        elif text is not None:
            self.text = text
            self.content = text.encode("utf-8")
        elif payload is not None:
            import json

            self.text = json.dumps(payload)
            self.content = self.text.encode("utf-8")
            self.headers.setdefault("Content-Type", "application/json")
        else:
            self.text = ""
            self.content = b""

    def json(self):
        if self._json_error:
            raise ValueError(self._json_error)
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.headers = {}
        self.calls = []

    def get(self, url, params, timeout):
        self.calls.append((url, params, timeout))
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def test_query_construction_and_date_format(settings_tmp):
    client = SamGovClient(settings_tmp, session=FakeSession([]))
    params = client.build_search_params(
        posted_from=datetime(2026, 7, 1),
        posted_to=datetime(2026, 7, 16),
        limit=10,
        offset=2,
        naics="541511",
    )
    assert params["postedFrom"] == "07/01/2026"
    assert params["postedTo"] == "07/16/2026"
    assert params["ncode"] == "541511"
    assert params["active"] == "true"
    assert params["offset"] == 2
    assert params["api_key"] == "test-key"
    assert "naicsCode" not in params


def test_query_rejects_over_one_year(settings_tmp):
    client = SamGovClient(settings_tmp, session=FakeSession([]))
    with pytest.raises(SamQueryError):
        client.build_search_params(
            posted_from=datetime(2024, 1, 1),
            posted_to=datetime(2025, 1, 2),
        )


def test_request_summary_redacts_key(settings_tmp):
    client = SamGovClient(settings_tmp, session=FakeSession([]))
    params = client.build_search_params(posted_from=datetime(2026, 7, 15), posted_to=datetime(2026, 7, 16))
    summary = client.request_summary(settings_tmp.sam_api_base_url, params)
    assert summary.params["api_key"] == "***MASKED***"
    assert "test-key" not in str(summary.__dict__)
    assert summary.api_key_status == "configured"


def test_pagination(settings_tmp):
    settings_tmp = replace(settings_tmp, max_results_per_query=2, sam_page_size=1)
    session = FakeSession(
        [
            FakeResponse(200, {"totalRecords": 2, "opportunitiesData": [{"noticeId": "1"}]}),
            FakeResponse(200, {"totalRecords": 2, "opportunitiesData": [{"noticeId": "2"}]}),
        ]
    )
    client = SamGovClient(settings_tmp, session=session)
    result = client.fetch_naics("541511", 10)
    assert result.status == "success"
    assert [row["noticeId"] for row in result.records] == ["1", "2"]
    assert len(session.calls) == 2
    assert session.calls[0][1]["api_key"] == "test-key"
    assert session.calls[0][1]["ncode"] == "541511"
    assert session.calls[0][1]["active"] == "true"
    assert session.calls[0][1]["limit"] == 1
    assert session.calls[1][1]["offset"] == 1


def test_200_zero_records(settings_tmp):
    session = FakeSession([FakeResponse(200, {"totalRecords": 0, "opportunitiesData": []})])
    result = SamGovClient(settings_tmp, session=session).fetch_naics("541511", 10)
    assert result.status == "success"
    assert result.records == []


def test_structured_400():
    summary = classify_response(FakeResponse(400, {"message": "Invalid Date Entered"}))
    assert summary.classification == "query_error"
    assert "Invalid Date" in summary.error_message


def test_401_and_403_classification():
    assert classify_response(FakeResponse(401, {"message": "invalid api_key"})).classification == "authentication_error"
    assert classify_response(FakeResponse(403, {"message": "forbidden"})).classification == "authorization_error"


def test_blank_404_classification():
    summary = classify_response(FakeResponse(404))
    assert summary.classification == "blank_gateway_404"
    assert "empty body" in summary.error_message


def test_structured_404_classification():
    summary = classify_response(FakeResponse(404, {"message": "No Data found"}))
    assert summary.classification == "structured_no_data_or_not_found"


def test_blank_404_on_configured_endpoint_reports_endpoint_issue(settings_tmp):
    session = FakeSession([FakeResponse(404)])
    result = SamGovClient(settings_tmp, session=session).fetch_naics("541511", 2)
    assert result.status == "failed"
    assert "empty body" in result.error_message


def test_429_and_5xx_classification():
    assert classify_response(FakeResponse(429, {"message": "rate limit"})).classification == "rate_limited"
    assert classify_response(FakeResponse(500, {"message": "server"})).classification == "service_error"
    assert classify_response(FakeResponse(502)).classification == "service_error"
    assert classify_response(FakeResponse(503)).classification == "service_error"


def test_timeout(settings_tmp):
    session = FakeSession([requests.exceptions.Timeout("slow"), requests.exceptions.Timeout("slow"), requests.exceptions.Timeout("slow")])
    result = SamGovClient(settings_tmp, session=session).fetch_naics("541511", 10)
    assert result.status == "failed"
    assert "timed out" in result.error_message


def test_invalid_json(settings_tmp):
    session = FakeSession([FakeResponse(200, text="not-json", json_error="bad json")])
    result = SamGovClient(settings_tmp, session=session).fetch_naics("541511", 10)
    assert result.status == "failed"
    assert "Invalid JSON" in result.error_message


class FastDiagnosticClient(SamGovClient):
    def __init__(self, settings, classification):
        super().__init__(settings, session=FakeSession([]))
        self.classification = classification

    def _diagnose_endpoint(self, endpoint, params):
        from app.sources.sam_gov import SamEndpointDiagnostic, SamResponseSummary

        diag = SamEndpointDiagnostic(endpoint=endpoint, request=self.request_summary(endpoint, params))
        diag.dns_ok = True
        diag.dns_addresses = ["127.0.0.1"]
        diag.tls_ok = True
        diag.tls_version = "TLSv1.3"
        diag.response = SamResponseSummary(
            status_code=200 if self.classification.startswith("ok") else 404,
            classification=self.classification,
            body_length=2 if self.classification.startswith("ok") else 0,
            json_present=self.classification.startswith("ok"),
            error_message="" if self.classification.startswith("ok") else "blank gateway 404",
        )
        return diag


def test_diagnostic_exit_codes(settings_tmp, tmp_path):
    code, _ = FastDiagnosticClient(settings_tmp, "ok_no_records").diagnose(output_dir=tmp_path / "ok")
    assert code == DIAG_OK
    code, _ = FastDiagnosticClient(settings_tmp, "authentication_error").diagnose(output_dir=tmp_path / "auth")
    assert code == DIAG_AUTH
    code, _ = FastDiagnosticClient(settings_tmp, "query_error").diagnose(output_dir=tmp_path / "query")
    assert code == DIAG_QUERY
    code, _ = FastDiagnosticClient(settings_tmp, "service_error").diagnose(output_dir=tmp_path / "svc")
    assert code == DIAG_SERVICE
    code, _ = FastDiagnosticClient(settings_tmp, "blank_gateway_404").diagnose(output_dir=tmp_path / "endpoint")
    assert code == DIAG_ENDPOINT
