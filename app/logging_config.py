from __future__ import annotations

import logging
import re
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Iterable

from .config import Settings


SECRET_PATTERNS = (
    re.compile(r"(api_key=)[^&\s]+", re.IGNORECASE),
    re.compile(r"(apikey=)[^&\s]+", re.IGNORECASE),
    re.compile(r"(authorization:\s*bearer\s+)[^\s]+", re.IGNORECASE),
    re.compile(r"(SMTP_APP_PASSWORD=)[^\s]+", re.IGNORECASE),
    re.compile(r"(SAM_API_KEY=)[^\s]+", re.IGNORECASE),
)


class SecretMaskingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        for pattern in SECRET_PATTERNS:
            message = pattern.sub(r"\1***MASKED***", message)
        record.msg = message
        record.args = ()
        return True


def configure_logging(settings: Settings, verbose: bool = False) -> None:
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    level = logging.DEBUG if verbose else logging.INFO
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    mask_filter = SecretMaskingFilter()

    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(level)

    log_file = settings.logs_dir / "ctg_opportunity_intelligence.log"
    file_handler = RotatingFileHandler(log_file, maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.addFilter(mask_filter)
    root.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    stream_handler.addFilter(mask_filter)
    root.addHandler(stream_handler)


def mask_text(text: str) -> str:
    for pattern in SECRET_PATTERNS:
        text = pattern.sub(r"\1***MASKED***", text)
    return text
