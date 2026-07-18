from __future__ import annotations

import json
import hashlib
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Sequence


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def json_text(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), default=str)


class Database:
    def __init__(self, path: Path, migrations_dir: Path):
        self.path = Path(path)
        self.migrations_dir = Path(migrations_dir)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA busy_timeout = 5000")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def migrate(self) -> list[int]:
        applied: list[int] = []
        with self.connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, applied_at TEXT NOT NULL)"
            )
            current = {int(row[0]) for row in conn.execute("SELECT version FROM schema_migrations")}
            for path in sorted(self.migrations_dir.glob("*.sql")):
                version = int(path.stem.split("_", 1)[0])
                if version in current:
                    continue
                conn.executescript(path.read_text(encoding="utf-8"))
                conn.execute(
                    "INSERT OR REPLACE INTO schema_migrations(version,name,applied_at) VALUES(?,?,?)",
                    (version, path.name, utc_now()),
                )
                applied.append(version)
        return applied

    def one(self, sql: str, params: Sequence[Any] = ()) -> sqlite3.Row | None:
        with self.connect() as conn:
            return conn.execute(sql, params).fetchone()

    def all(self, sql: str, params: Sequence[Any] = ()) -> list[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(sql, params).fetchall()

    def execute(self, sql: str, params: Sequence[Any] = ()) -> None:
        with self.connect() as conn:
            conn.execute(sql, params)

    def audit(
        self,
        action: str,
        object_type: str,
        object_id: str,
        *,
        organization_id: str | None,
        actor_user_id: str | None,
        before: Any = None,
        after: Any = None,
        source: str = "web",
        rule_version: str | None = None,
    ) -> str:
        event_id = new_id("aud")
        created_at = utc_now()
        before_json = json_text(before) if before is not None else None
        after_json = json_text(after) if after is not None else None
        with self.connect() as conn:
            previous = conn.execute(
                "SELECT event_hash FROM audit_events WHERE organization_id IS ? ORDER BY created_at DESC,id DESC LIMIT 1",
                (organization_id,),
            ).fetchone()
            previous_hash = previous["event_hash"] if previous and previous["event_hash"] else ""
            canonical = json_text({
                "id": event_id, "organization_id": organization_id, "actor_user_id": actor_user_id,
                "action": action, "object_type": object_type, "object_id": object_id,
                "before": before_json, "after": after_json, "source": source,
                "rule_version": rule_version, "created_at": created_at, "previous_hash": previous_hash,
            })
            event_hash = hashlib.sha256(canonical.encode()).hexdigest()
            conn.execute(
                """INSERT INTO audit_events(id,organization_id,actor_user_id,action,object_type,object_id,before_json,after_json,source,rule_version,created_at,previous_hash,event_hash)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (event_id, organization_id, actor_user_id, action, object_type, object_id, before_json, after_json,
                 source, rule_version, created_at, previous_hash or None, event_hash),
            )
        return event_id
