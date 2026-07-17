from __future__ import annotations

from pathlib import Path

import pytest

from app.config import Settings


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def settings_tmp(tmp_path: Path) -> Settings:
    return Settings(
        root=PROJECT_ROOT,
        sam_api_key="test-key",
        database_path=tmp_path / "data" / "ctg.db",
        reports_dir=tmp_path / "reports",
        logs_dir=tmp_path / "logs",
        backups_dir=tmp_path / "backups",
        lock_path=tmp_path / "data" / "scan.lock",
        email_enabled=False,
    )


@pytest.fixture
def sam_record():
    return {
        "noticeId": "abc-123",
        "solicitationNumber": "SOL-1",
        "title": "Custom software portal development",
        "description": "Develop a workflow automation dashboard and API integration.",
        "department": "Test Agency",
        "subTier": "Sub Agency",
        "office": "IT Office",
        "type": "Solicitation",
        "postedDate": "2026-07-15",
        "responseDeadLine": "2026-08-15T17:00:00Z",
        "archiveDate": "2026-09-01",
        "naicsCode": "541511",
        "classificationCode": "DA01",
        "typeOfSetAside": "SBA",
        "typeOfSetAsideDescription": "Small Business Set-Aside",
        "placeOfPerformance": {"state": {"code": "MN"}, "country": {"code": "USA"}},
        "pointOfContact": [{"type": "primary", "fullName": "Jane Doe", "email": "jane@example.test"}],
        "uiLink": "https://sam.gov/opp/abc",
        "resourceLinks": [{"name": "Attachment", "url": "https://sam.gov/file"}],
        "active": True,
    }
