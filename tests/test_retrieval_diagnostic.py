from __future__ import annotations

import json

from app.services.retrieval_diagnostic_service import RetrievalDiagnosticService
from app.sources.sam_gov import SamGovClient


class FakeElapsed:
    def total_seconds(self):
        return 0.01


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.status_code = status_code
        self._payload = payload
        self.headers = {"Content-Type": "application/json"}
        self.elapsed = FakeElapsed()
        self.text = json.dumps(payload)
        self.content = self.text.encode("utf-8")

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, params, timeout):
        self.calls.append((url, dict(params), timeout))
        return self.responses.pop(0)


def test_retrieval_diagnostic_reports_overlap_and_writes_artifacts(settings_tmp, tmp_path):
    session = FakeSession(
        [
            FakeResponse(
                {
                    "totalRecords": 1,
                    "opportunitiesData": [
                        {"noticeId": "same-notice", "title": "One", "naicsCode": "541511"},
                    ],
                }
            ),
            FakeResponse(
                {
                    "totalRecords": 1,
                    "opportunitiesData": [
                        {"noticeId": "same-notice", "title": "Two", "naicsCode": "541512"},
                    ],
                }
            ),
        ]
    )
    client = SamGovClient(settings_tmp, session=session)
    result = RetrievalDiagnosticService(settings_tmp, client=client).run(
        naics_codes=["541511", "541512"],
        days_back=2,
        limit=1,
        report_dir=tmp_path / "retrieval",
    )

    assert result["summary"]["query_count"] == 2
    assert result["summary"]["cross_naics_overlap_count"] == 1
    assert result["summary"]["conclusion"] == "cross_naics_overlap_detected"
    assert result["overlapping_notice_ids"]["same-notice"] == ["541511", "541512"]
    assert (tmp_path / "retrieval" / "retrieval_diagnostic.json").exists()
    assert (tmp_path / "retrieval" / "retrieval_diagnostic.csv").exists()
    assert (tmp_path / "retrieval" / "retrieval_diagnostic.html").exists()
    assert session.calls[0][1]["api_key"] == "test-key"
    assert "test-key" not in json.dumps(result)


def test_retrieval_diagnostic_reports_returned_naics_mismatch(settings_tmp, tmp_path):
    session = FakeSession(
        [
            FakeResponse(
                {
                    "totalRecords": 1,
                    "opportunitiesData": [
                        {"noticeId": "mismatch", "title": "Mismatch", "naicsCode": "999999"},
                    ],
                }
            )
        ]
    )
    client = SamGovClient(settings_tmp, session=session)
    result = RetrievalDiagnosticService(settings_tmp, client=client).run(
        naics_codes=["541511"],
        days_back=2,
        limit=1,
        report_dir=tmp_path / "retrieval",
    )

    assert result["summary"]["returned_naics_mismatch_count"] == 1
    assert result["summary"]["conclusion"] == "returned_naics_mismatch_detected"
    assert result["queries"][0]["returned_naics_codes"] == ["999999"]
