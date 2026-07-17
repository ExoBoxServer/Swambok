from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List

from ..config import Settings


SOURCE_ITEMS = [
    "app",
    "config",
    "docs",
    "scripts",
    "tests",
    "README.md",
    "requirements.txt",
    "pytest.ini",
    ".env.example",
    ".gitignore",
    "run-scan.cmd",
    "run-dashboard.cmd",
    "install-task.ps1",
    "install-dashboard-task.ps1",
    "uninstall-task.ps1",
    "uninstall-dashboard-task.ps1",
    "backup.ps1",
    "restore.ps1",
    "docker-compose.yml",
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class BackupService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def create_backup(self, destination: Path | None = None) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        root = destination or (self.settings.backups_dir / timestamp)
        root.mkdir(parents=True, exist_ok=False)
        manifest: Dict[str, object] = {
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "source_root": str(self.settings.root),
            "backup_root": str(root),
            "items": [],
        }
        self._copy_source(root / "source", manifest)
        self._copy_if_exists(self.settings.database_path, root / "database" / self.settings.database_path.name, manifest, "database")
        self._copy_tree_if_exists(self.settings.reports_dir, root / "reports", manifest, "reports")
        self._copy_tree_if_exists(self.settings.logs_dir, root / "logs", manifest, "logs")
        self._copy_if_exists(self.settings.root / ".env", root / "configuration" / ".env", manifest, "configuration")
        (root / "rollback_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=True), encoding="utf-8")
        return root

    def restore_backup(self, backup_root: Path, target_root: Path | None = None) -> Path:
        backup_root = Path(backup_root)
        target = target_root or self.settings.root
        if not (backup_root / "rollback_manifest.json").exists():
            raise ValueError(f"Backup manifest not found: {backup_root}")
        if (backup_root / "source").exists():
            for item in (backup_root / "source").iterdir():
                dest = target / item.name
                if item.is_dir():
                    if dest.exists():
                        shutil.rmtree(dest)
                    shutil.copytree(item, dest)
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(item, dest)
        self._restore_optional(backup_root / "database", target / "data")
        self._restore_optional(backup_root / "reports", target / "reports")
        self._restore_optional(backup_root / "configuration", target)
        return target

    def validate_backup(self, backup_root: Path) -> bool:
        manifest_path = Path(backup_root) / "rollback_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for item in manifest.get("items", []):
            path = Path(item["backup_path"])
            if item.get("kind") == "file" and item.get("sha256"):
                if not path.exists() or sha256_file(path) != item["sha256"]:
                    return False
        return True

    def _copy_source(self, destination: Path, manifest: Dict[str, object]) -> None:
        destination.mkdir(parents=True, exist_ok=True)
        for item in SOURCE_ITEMS:
            source = self.settings.root / item
            if source.is_dir():
                shutil.copytree(source, destination / item, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"))
                self._manifest_tree(source, destination / item, manifest, "source")
            elif source.is_file():
                shutil.copy2(source, destination / item)
                self._manifest_file(source, destination / item, manifest, "source")

    def _copy_if_exists(self, source: Path, destination: Path, manifest: Dict[str, object], group: str) -> None:
        if source.exists() and source.is_file():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            self._manifest_file(source, destination, manifest, group)

    def _copy_tree_if_exists(self, source: Path, destination: Path, manifest: Dict[str, object], group: str) -> None:
        if source.exists() and source.is_dir():
            shutil.copytree(source, destination, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"))
            self._manifest_tree(source, destination, manifest, group)

    def _manifest_file(self, source: Path, backup: Path, manifest: Dict[str, object], group: str) -> None:
        manifest["items"].append(
            {
                "group": group,
                "kind": "file",
                "source_path": str(source),
                "backup_path": str(backup),
                "sha256": sha256_file(backup),
            }
        )

    def _manifest_tree(self, source: Path, backup: Path, manifest: Dict[str, object], group: str) -> None:
        manifest["items"].append(
            {
                "group": group,
                "kind": "directory",
                "source_path": str(source),
                "backup_path": str(backup),
            }
        )

    def _restore_optional(self, source: Path, destination: Path) -> None:
        if not source.exists():
            return
        destination.mkdir(parents=True, exist_ok=True)
        for item in source.iterdir():
            dest = destination / item.name
            if item.is_dir():
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)
