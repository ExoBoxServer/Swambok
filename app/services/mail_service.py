from __future__ import annotations

import logging
import smtplib
from email.message import EmailMessage
from pathlib import Path
from typing import Iterable, Optional

from ..config import Settings
from ..database import Database

log = logging.getLogger(__name__)


class MailService:
    def __init__(self, settings: Settings, db: Database):
        self.settings = settings
        self.db = db

    def send_digest(
        self,
        scan_run_id: Optional[int],
        subject: str,
        text_body: str,
        html_body: str,
        attachments: Iterable[Path] = (),
        kind: str = "scan_digest",
    ) -> str:
        if not self.settings.email_enabled:
            self.db.record_email(scan_run_id, kind, "skipped", self.settings.email_to, subject, "EMAIL_ENABLED is false.")
            return "skipped"
        if not self.settings.configured_for_email:
            self.db.record_email(scan_run_id, kind, "not_configured", self.settings.email_to, subject, "SMTP credentials are incomplete.")
            return "not_configured"

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self.settings.email_from
        message["To"] = self.settings.email_to
        message.set_content(text_body)
        message.add_alternative(html_body, subtype="html")
        for attachment in attachments:
            path = Path(attachment)
            if not path.exists():
                continue
            message.add_attachment(
                path.read_bytes(),
                maintype="text",
                subtype="html" if path.suffix.lower() == ".html" else "plain",
                filename=path.name,
            )

        try:
            with smtplib.SMTP_SSL(self.settings.smtp_host, self.settings.smtp_port, timeout=60) as smtp:
                smtp.login(self.settings.smtp_username, self.settings.smtp_app_password)
                smtp.send_message(message)
            self.db.record_email(scan_run_id, kind, "sent", self.settings.email_to, subject)
            return "sent"
        except Exception as exc:
            log.warning("Email delivery failed: %s", exc)
            self.db.record_email(scan_run_id, kind, "failed", self.settings.email_to, subject, str(exc))
            return "failed"

    def send_test(self) -> str:
        return self.send_digest(
            None,
            "CTG Opportunity Intelligence test email",
            "This is a harmless CTG Opportunity Intelligence email test.",
            "<p>This is a harmless CTG Opportunity Intelligence email test.</p>",
            (),
            kind="test",
        )
