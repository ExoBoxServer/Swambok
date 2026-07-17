from app.config import Settings, load_settings, mask_secret, masked_mapping, validate_required
from app.logging_config import mask_text


def test_secret_masking():
    assert mask_secret("abcdef") == "***"
    assert masked_mapping({"SAM_API_KEY": "abcdef", "DASHBOARD_HOST": "127.0.0.1"})["SAM_API_KEY"] == "***"
    assert "SECRET" not in mask_text("https://x.test?api_key=SECRET&limit=1")


def test_validate_required_email(settings_tmp):
    settings = Settings(
        root=settings_tmp.root,
        sam_api_key="key",
        database_path=settings_tmp.database_path,
        reports_dir=settings_tmp.reports_dir,
        logs_dir=settings_tmp.logs_dir,
        backups_dir=settings_tmp.backups_dir,
        lock_path=settings_tmp.lock_path,
        email_enabled=True,
        smtp_app_password="",
    )
    issues = list(validate_required(settings))
    assert any("SMTP_APP_PASSWORD" in issue for issue in issues)


def test_env_file_overrides_process_environment(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("SAM_API_KEY=from-file\nSAM_PAGE_SIZE=7\n", encoding="utf-8")
    monkeypatch.setenv("SAM_API_KEY", "from-process")
    monkeypatch.delenv("SAM_PAGE_SIZE", raising=False)

    settings = load_settings(env_file=env_file)

    assert settings.sam_api_key == "from-file"
    assert settings.sam_page_size == 7
