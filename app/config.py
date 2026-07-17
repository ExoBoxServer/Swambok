from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Optional

from dotenv import load_dotenv


SECRET_KEYS = (
    "KEY",
    "PASSWORD",
    "TOKEN",
    "SECRET",
    "AUTHORIZATION",
    "SMTP_APP_PASSWORD",
)


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return int(value)


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return float(value)


def _path_from_env(name: str, default: Path) -> Path:
    value = os.getenv(name)
    return Path(value).expanduser() if value else default


def mask_secret(value: Optional[str], visible: int = 0) -> str:
    if not value:
        return ""
    value = str(value)
    if visible <= 0:
        return "***"
    if len(value) <= visible:
        return "***"
    return f"{value[:visible]}***"


def masked_mapping(values: Dict[str, object]) -> Dict[str, object]:
    masked: Dict[str, object] = {}
    for key, value in values.items():
        if any(marker in key.upper() for marker in SECRET_KEYS):
            masked[key] = mask_secret(str(value) if value is not None else "")
        else:
            masked[key] = value
    return masked


@dataclass(frozen=True)
class Settings:
    root: Path
    product_name: str = "Computer_TG Opportunity Intelligence"
    product_short_name: str = "CTG Opportunity Intelligence"
    sam_api_key: str = ""
    sam_api_base_url: str = "https://api.sam.gov/prod/opportunities/v2/search"
    scan_lookback_days: int = 10
    max_results_per_query: int = 100
    sam_page_size: int = 100
    request_timeout_seconds: int = 30
    request_delay_seconds: float = 1.0
    max_retries: int = 3
    min_score: int = 0
    user_agent: str = "Computer_TG-Opportunity-Intelligence/1.0"
    database_path: Path = field(default_factory=Path)
    reports_dir: Path = field(default_factory=Path)
    logs_dir: Path = field(default_factory=Path)
    backups_dir: Path = field(default_factory=Path)
    lock_path: Path = field(default_factory=Path)
    extra_report_output_path: Optional[Path] = None
    email_enabled: bool = False
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 465
    smtp_username: str = "dahlerhouse@gmail.com"
    smtp_app_password: str = ""
    email_to: str = "puterthegame@gmail.com"
    email_from: str = "dahlerhouse@gmail.com"
    dashboard_host: str = "127.0.0.1"
    dashboard_port: int = 8088
    dashboard_auth_enabled: bool = False
    dashboard_admin_username: str = "admin"
    dashboard_admin_password: str = ""
    ai_review_enabled: bool = False
    ai_provider: str = "disabled"
    ai_base_url: str = ""
    ai_model: str = ""
    ai_api_key: str = ""
    task_name: str = "Computer_TG Opportunity Intelligence Weekly Scan"
    ctg_small_business: bool = True
    ctg_wosb: bool = False
    ctg_edwosb: bool = False
    ctg_sdvosb: bool = False
    ctg_vosb: bool = False
    ctg_hubzone: bool = False
    ctg_8a: bool = False

    @property
    def configured_for_email(self) -> bool:
        return bool(
            self.email_enabled
            and self.smtp_host
            and self.smtp_username
            and self.smtp_app_password
            and self.email_to
        )

    @property
    def configured_for_ai(self) -> bool:
        return bool(
            self.ai_review_enabled
            and self.ai_provider.lower() != "disabled"
            and self.ai_base_url
            and self.ai_model
            and self.ai_api_key
        )

    def ensure_directories(self) -> None:
        for path in (
            self.database_path.parent,
            self.reports_dir,
            self.logs_dir,
            self.backups_dir,
            self.lock_path.parent,
        ):
            path.mkdir(parents=True, exist_ok=True)

    def safe_status(self) -> Dict[str, object]:
        return masked_mapping(
            {
                "product_name": self.product_name,
                "sam_api_base_url": self.sam_api_base_url,
                "sam_api_key_present": bool(self.sam_api_key),
                "scan_lookback_days": self.scan_lookback_days,
                "max_results_per_query": self.max_results_per_query,
                "sam_page_size": self.sam_page_size,
                "database_path": str(self.database_path),
                "reports_dir": str(self.reports_dir),
                "logs_dir": str(self.logs_dir),
                "backups_dir": str(self.backups_dir),
                "extra_report_output_path": str(self.extra_report_output_path) if self.extra_report_output_path else "",
                "email_enabled": self.email_enabled,
                "smtp_host": self.smtp_host,
                "smtp_username": self.smtp_username,
                "smtp_app_password": self.smtp_app_password,
                "email_to": self.email_to,
                "dashboard_host": self.dashboard_host,
                "dashboard_port": self.dashboard_port,
                "dashboard_auth_enabled": self.dashboard_auth_enabled,
                "ai_review_enabled": self.ai_review_enabled,
                "ai_provider": self.ai_provider,
                "ai_base_url": self.ai_base_url,
                "ai_model": self.ai_model,
                "ai_api_key": self.ai_api_key,
                "ctg_small_business": self.ctg_small_business,
                "ctg_wosb": self.ctg_wosb,
                "ctg_edwosb": self.ctg_edwosb,
                "ctg_sdvosb": self.ctg_sdvosb,
                "ctg_vosb": self.ctg_vosb,
                "ctg_hubzone": self.ctg_hubzone,
                "ctg_8a": self.ctg_8a,
            }
        )


def load_settings(env_file: Optional[Path] = None) -> Settings:
    root = project_root()
    env_path = env_file or root / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=True)

    legacy_days = _env_int("DAYS_BACK", 10)
    legacy_limit = _env_int("MAX_RESULTS_PER_NAICS", 100)
    extra_report = os.getenv("EXTRA_REPORT_OUTPUT_PATH") or os.getenv("GDRIVE_OUTPUT_PATH")

    settings = Settings(
        root=root,
        sam_api_key=os.getenv("SAM_API_KEY", "").strip(),
        sam_api_base_url=os.getenv("SAM_API_BASE_URL", "https://api.sam.gov/prod/opportunities/v2/search").strip(),
        scan_lookback_days=_env_int("SCAN_LOOKBACK_DAYS", legacy_days),
        max_results_per_query=_env_int("MAX_RESULTS_PER_QUERY", legacy_limit),
        sam_page_size=_env_int("SAM_PAGE_SIZE", 100),
        request_timeout_seconds=_env_int("REQUEST_TIMEOUT_SECONDS", 30),
        request_delay_seconds=_env_float("REQUEST_DELAY_SECONDS", 1.0),
        max_retries=_env_int("MAX_RETRIES", 3),
        min_score=_env_int("MIN_SCORE", 0),
        user_agent=os.getenv("USER_AGENT", "Computer_TG-Opportunity-Intelligence/1.0"),
        database_path=_path_from_env("DATABASE_PATH", root / "data" / "ctg_opportunity_intelligence.db"),
        reports_dir=_path_from_env("REPORTS_DIR", root / "reports"),
        logs_dir=_path_from_env("LOGS_DIR", root / "logs"),
        backups_dir=_path_from_env("BACKUPS_DIR", root / "backups"),
        lock_path=_path_from_env("LOCK_PATH", root / "data" / "scan.lock"),
        extra_report_output_path=Path(extra_report).expanduser() if extra_report else None,
        email_enabled=_env_bool("EMAIL_ENABLED", False),
        smtp_host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
        smtp_port=_env_int("SMTP_PORT", 465),
        smtp_username=os.getenv("SMTP_USERNAME", "dahlerhouse@gmail.com"),
        smtp_app_password=os.getenv("SMTP_APP_PASSWORD", ""),
        email_to=os.getenv("EMAIL_TO", "puterthegame@gmail.com"),
        email_from=os.getenv("EMAIL_FROM", os.getenv("SMTP_USERNAME", "dahlerhouse@gmail.com")),
        dashboard_host=os.getenv("DASHBOARD_HOST", "127.0.0.1"),
        dashboard_port=_env_int("DASHBOARD_PORT", 8088),
        dashboard_auth_enabled=_env_bool("DASHBOARD_AUTH_ENABLED", False),
        dashboard_admin_username=os.getenv("DASHBOARD_ADMIN_USERNAME", "admin"),
        dashboard_admin_password=os.getenv("DASHBOARD_ADMIN_PASSWORD", ""),
        ai_review_enabled=_env_bool("AI_REVIEW_ENABLED", False),
        ai_provider=os.getenv("AI_PROVIDER", "disabled"),
        ai_base_url=os.getenv("AI_BASE_URL", ""),
        ai_model=os.getenv("AI_MODEL", ""),
        ai_api_key=os.getenv("AI_API_KEY", ""),
        ctg_small_business=_env_bool("CTG_SMALL_BUSINESS", True),
        ctg_wosb=_env_bool("CTG_WOSB", False),
        ctg_edwosb=_env_bool("CTG_EDWOSB", False),
        ctg_sdvosb=_env_bool("CTG_SDVOSB", False),
        ctg_vosb=_env_bool("CTG_VOSB", False),
        ctg_hubzone=_env_bool("CTG_HUBZONE", False),
        ctg_8a=_env_bool("CTG_8A", False),
    )
    return settings


def validate_required(settings: Settings, require_api_key: bool = True) -> Iterable[str]:
    if require_api_key and not settings.sam_api_key:
        yield "SAM_API_KEY is not configured."
    if settings.email_enabled and not settings.smtp_app_password:
        yield "EMAIL_ENABLED is true but SMTP_APP_PASSWORD is not configured."
    if settings.dashboard_auth_enabled and not settings.dashboard_admin_password:
        yield "DASHBOARD_AUTH_ENABLED is true but DASHBOARD_ADMIN_PASSWORD is not configured."
    if settings.dashboard_host not in {"127.0.0.1", "localhost", "0.0.0.0"}:
        yield "DASHBOARD_HOST should be 127.0.0.1 unless LAN mode is intentionally enabled by the runtime controller."
