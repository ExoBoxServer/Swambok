from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from swambok.config import load_settings
from swambok.db import Database
from swambok.seed import seed_demo
from swambok.web import create_app


@pytest.fixture
def sw_settings(tmp_path: Path):
    base = load_settings()
    return replace(base, database_path=tmp_path / "swambok-test.db", demo_mode=True, secret_key="test-secret", cookie_secure=False)


@pytest.fixture
def sw_db(sw_settings):
    database = Database(sw_settings.database_path, sw_settings.migrations_dir)
    seed_demo(database, sw_settings, reset=True)
    return database


@pytest.fixture
def client(sw_settings, sw_db):
    return TestClient(create_app(sw_settings))


def login_as(client: TestClient, account: str = "owner") -> str:
    response = client.post(f"/demo-login/{account}", follow_redirects=False)
    assert response.status_code == 303
    client.cookies.update(response.cookies)
    page = client.get("/")
    assert page.status_code == 200
    match = re.search(r'name="csrf-token" content="([^"]+)"', page.text)
    assert match
    return match.group(1)


@pytest.fixture
def logged_client(client):
    csrf = login_as(client)
    return client, {"X-CSRF-Token": csrf}
