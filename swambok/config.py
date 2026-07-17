from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    root: Path
    database_path: Path
    demo_mode: bool
    secret_key: str
    session_hours: int
    cookie_secure: bool
    host: str
    port: int
    sam_api_key: str
    sam_api_url: str
    grants_api_key: str
    grants_api_url: str
    openai_api_key: str
    openai_base_url: str
    openai_model: str
    openai_timeout: int
    openai_retries: int
    openai_max_input_chars: int
    openai_max_output_tokens: int

    @property
    def fixture_dir(self) -> Path:
        return self.root / "fixtures"

    @property
    def migrations_dir(self) -> Path:
        return self.root / "migrations"

    @property
    def live_sam_enabled(self) -> bool:
        return bool(self.sam_api_key) and not self.demo_mode

    @property
    def live_grants_enabled(self) -> bool:
        return bool(self.grants_api_key) and not self.demo_mode

    @property
    def ai_enabled(self) -> bool:
        return bool(self.openai_api_key) and not self.demo_mode


def load_settings(env_file: Path | None = None) -> Settings:
    root = project_root()
    load_dotenv(env_file or root / ".env", override=False)
    db_value = os.getenv("SWAMBOK_DATABASE_PATH", "data/swambok.db")
    db_path = Path(db_value)
    if not db_path.is_absolute():
        db_path = root / db_path
    return Settings(
        root=root,
        database_path=db_path,
        demo_mode=_bool("SWAMBOK_DEMO_MODE", True),
        secret_key=os.getenv("SWAMBOK_SECRET_KEY", "dev-only-change-before-production"),
        session_hours=_int("SWAMBOK_SESSION_HOURS", 12),
        cookie_secure=_bool("SWAMBOK_COOKIE_SECURE", False),
        host=os.getenv("SWAMBOK_HOST", "127.0.0.1"),
        port=_int("SWAMBOK_PORT", 8092),
        sam_api_key=os.getenv("SAM_API_KEY", ""),
        sam_api_url=os.getenv("SAM_API_BASE_URL", "https://api.sam.gov/prod/opportunities/v2/search"),
        grants_api_key=os.getenv("GRANTS_API_KEY", ""),
        grants_api_url=os.getenv("GRANTS_API_BASE_URL", "https://api.simpler.grants.gov/v1/opportunities/search"),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-5.6-sol"),
        openai_timeout=_int("OPENAI_TIMEOUT_SECONDS", 45),
        openai_retries=min(3, max(0, _int("OPENAI_MAX_RETRIES", 2))),
        openai_max_input_chars=_int("OPENAI_MAX_INPUT_CHARS", 24000),
        openai_max_output_tokens=_int("OPENAI_MAX_OUTPUT_TOKENS", 2500),
    )
