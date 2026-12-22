"""Opt-in synthetic request-to-worker public Learn smoke; prints status only."""

import json
import os
import tempfile
from pathlib import Path
from uuid import uuid4

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from bidclarity.application.jobs import tick
from bidclarity.core.settings import ROOT, Settings
from bidclarity.main import create_app

with tempfile.TemporaryDirectory(dir=ROOT / ".local") as directory:
    database_url = f"sqlite:///{(Path(directory) / 'smoke.db').as_posix()}"
    os.environ["BC_DATABASE_URL"] = database_url
    command.upgrade(Config(str(ROOT / "services/backend/alembic.ini")), "head")
    app = create_app(Settings(database_url=database_url))
    db = app.state.service.db
    try:
        with TestClient(app) as client:
            token = client.post("/api/v1/sessions").json()["token"]
            headers = {"Authorization": f"Bearer {token}"}
            created = client.post(
                "/api/v1/opportunities", headers=headers,
                json={"name": "Synthetic live refresh smoke", "idempotency_key": str(uuid4())},
            )
            created.raise_for_status()
            obj = created.json()
            for _ in range(10):
                if not tick(db):
                    break
            opportunity = client.get(f"/api/v1/opportunities/{obj['id']}", headers=headers).json()
            requested = client.post(
                f"/api/v1/opportunities/{obj['id']}/guidance/F-DR-01/refresh",
                headers=headers,
                json={"expected_revision": opportunity["revision"], "idempotency_key": str(uuid4())},
            )
            requested.raise_for_status()
            worked = tick(db)
            job = client.get(
                f"/api/v1/opportunities/{obj['id']}/jobs/{requested.json()['id']}",
                headers=headers,
            ).json()
            current = client.get(f"/api/v1/opportunities/{obj['id']}", headers=headers).json()
            print(json.dumps({
                "worker_ran": worked,
                "job_state": job["state"],
                "research_status": job["research_status"],
                "search_fetch_calls": job["provider_calls"],
                "candidate_staged": bool(current["guidance_candidates"]),
                "review_state": current["guidance_candidates"][0]["state"] if current["guidance_candidates"] else None,
            }))
            if (
                not worked
                or job["research_status"] != "source-validated"
                or len(current["guidance_candidates"]) != 1
                or current["guidance_candidates"][0]["state"] != "awaiting-review"
            ):
                raise SystemExit(1)
    finally:
        db.engine.dispose()
