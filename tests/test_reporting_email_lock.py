from pathlib import Path

from app.database import Database
from app.reporting.html_report import render_html_report
from app.services.mail_service import MailService
from app.services.scanner_service import scan_lock


def test_html_escaping():
    context = {
        "summary": {
            "status": "success",
            "duration_seconds": 1,
            "request_count": 1,
            "total_opportunities": 1,
            "new_count": 1,
            "changed_count": 0,
            "high_priority_count": 0,
            "review_count": 1,
            "teaming_count": 0,
            "skipped_count": 0,
        },
        "failed_queries": [],
        "errors": [],
        "opportunities": [
            {
                "title": "<script>alert(1)</script>",
                "agency": "Agency",
                "overall_score": 50,
                "recommendation": "REVIEW",
                "pursuit_model": "Research Only",
                "reasons": [],
                "risks": [],
                "blockers": [],
                "changes": [],
            }
        ],
    }
    html = render_html_report(context)
    assert "alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_email_failure_recorded(settings_tmp, monkeypatch):
    db = Database(settings_tmp.database_path)
    db.initialize()
    object.__setattr__(settings_tmp, "email_enabled", True)
    object.__setattr__(settings_tmp, "smtp_app_password", "password")

    class BrokenSMTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            raise RuntimeError("smtp down")

        def __exit__(self, *args):
            return False

    monkeypatch.setattr("smtplib.SMTP_SSL", BrokenSMTP)
    status = MailService(settings_tmp, db).send_test()
    assert status == "failed"


def test_lock_prevents_overlap(tmp_path):
    lock = tmp_path / "scan.lock"
    with scan_lock(lock):
        try:
            with scan_lock(lock):
                assert False, "second lock should not open"
        except RuntimeError:
            pass
