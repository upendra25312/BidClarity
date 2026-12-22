import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.engine import make_url

from bidclarity.application.jobs import tick
from bidclarity.core.settings import Settings
from bidclarity.main import create_app
from bidclarity.persistence.database import metadata


@pytest.fixture
def client(tmp_path, monkeypatch):
    url = os.getenv("BC_TEST_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    parsed = make_url(url)
    if parsed.get_backend_name() != "sqlite":
        assert parsed.host in {"localhost", "127.0.0.1"} and parsed.database == "bidclarity_test", (
            "Test database must be named bidclarity_test on loopback"
        )
    monkeypatch.setenv("BC_DATABASE_URL", url)
    config = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    command.upgrade(config, "head")
    app = create_app(Settings(database_url=url))
    db = app.state.service.db
    with db.transaction() as connection:
        for table in reversed(metadata.sorted_tables):
            connection.execute(table.delete())
    with TestClient(app) as test_client:
        yield test_client
    db.engine.dispose()


def session(client):
    response = client.post("/api/v1/sessions")
    assert response.status_code == 201
    return {"Authorization": "Bearer " + response.json()["token"]}


def sample(client, headers):
    response = client.post(
        "/api/v1/opportunities",
        headers=headers,
        json={"name": "Synthetic Harbor", "idempotency_key": str(uuid4())},
    )
    assert response.status_code == 201, response.text
    obj = response.json()
    for _ in range(10):
        if not tick(client.app.state.service.db):
            break
    response = client.get(f"/api/v1/opportunities/{obj['id']}", headers=headers)
    obj = response.json()
    job = client.get(
        f"/api/v1/opportunities/{obj['id']}/jobs/{obj['job_id']}", headers=headers
    ).json()
    assert job["state"] == "completed", job
    return obj
