from pathlib import Path

from fastapi.testclient import TestClient

from app.database import Database
from app.services.backup_service import BackupService
from app.web.app import create_app


def test_dashboard_health(settings_tmp):
    db = Database(settings_tmp.database_path)
    db.initialize()
    client = TestClient(create_app(settings_tmp))
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_backup_and_restore(settings_tmp):
    db = Database(settings_tmp.database_path)
    db.initialize()
    backup = BackupService(settings_tmp).create_backup()
    assert (backup / "rollback_manifest.json").exists()
    assert BackupService(settings_tmp).validate_backup(backup)
    target = settings_tmp.backups_dir / "restore-target"
    BackupService(settings_tmp).restore_backup(backup, target)
    assert (target / "app").exists()
