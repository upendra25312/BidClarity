import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from io import BytesIO
from zipfile import ZipFile

import pytest
from conftest import sample, session
from openpyxl import load_workbook
from sqlalchemy import select, update

from bidclarity.application import jobs as job_module
from bidclarity.application.jobs import tick
from bidclarity.application.pipeline import run_stage
from bidclarity.core.errors import DomainError
from bidclarity.integrations.fixtures import research_fixture
from bidclarity.integrations.learn import ResearchResult
from bidclarity.persistence.database import jobs, load_opportunity, save_opportunity, sessions
from bidclarity.schemas.models import Opportunity


def path(obj, suffix=""):
    return f"/api/v1/opportunities/{obj['id']}{suffix}"


def test_fabricated_guidance_and_rule_dependency_fail_validation(client):
    headers = session(client)
    original = sample(client, headers)
    obj = Opportunity.model_validate(original)
    obj.findings[0].evidence[0].url = "https://learn.microsoft.com/azure/fabricated"
    with pytest.raises(DomainError, match="Recorded guidance"):
        run_stage(obj, "validate-evidence")
    obj = Opportunity.model_validate(original)
    obj.findings[0].rule_version = "unsupported-version"
    with pytest.raises(DomainError, match="Finding dependency"):
        run_stage(obj, "validate-evidence")


def live_recovery_result():
    evidence = research_fixture().model_copy(
        update={
            "mode": "live-mcp",
            "url": "https://learn.microsoft.com/azure/reliability/concept-business-continuity-high-availability-disaster-recovery",
            "retrieved_at": datetime.now(UTC).isoformat(),
            "review_status": "source-validated",
            "source_hash": "a" * 64,
        }
    )
    return ResearchResult(
        status="source-validated", evidence=evidence, source_hash=evidence.source_hash
    )


def test_explicit_refresh_job_stages_review_candidate_without_changing_issued_export(client, monkeypatch):
    headers, outsider = session(client), session(client)
    obj = approve(client, headers, sample(client, headers))
    obj = approve(client, headers, obj, 1)
    register = issue(client, headers, obj)
    original = client.get(path(obj, f"/issues/{register['id']}/client"), headers=headers).content
    obj = client.get(path(obj), headers=headers).json()
    refresh_path = path(obj, "/guidance/F-DR-01/refresh")
    command = {"expected_revision": obj["revision"], "idempotency_key": "refresh-once"}
    assert client.post(refresh_path, headers=outsider, json=command).status_code == 404
    requested = client.post(refresh_path, headers=headers, json=command)
    assert requested.status_code == 202, requested.text
    job = requested.json()
    assert job["kind"] == "guidance-refresh"
    assert job["mode"] == "live-mcp"
    assert job["state"] == "queued"
    assert client.post(refresh_path, headers=headers, json=command).json()["id"] == job["id"]
    current = client.get(path(obj), headers=headers).json()
    assert client.post(refresh_path, headers=headers, json={**command, "idempotency_key": "another-key", "expected_revision": current["revision"]}).status_code == 409
    assert client.get(path(obj, f"/jobs/{job['id']}"), headers=outsider).status_code == 404

    calls = []

    async def fake_research(topic, *, live, refresh):
        calls.append((topic, live, refresh))
        return live_recovery_result()

    monkeypatch.setattr(job_module, "research", fake_research)
    assert tick(client.app.state.service.db)
    assert calls == [("recovery-objectives", True, True)]
    completed = client.get(path(obj, f"/jobs/{job['id']}"), headers=headers).json()
    assert completed["state"] == "completed"
    assert completed["research_status"] == "source-validated"
    assert completed["candidate_id"]
    staged = client.get(path(obj), headers=headers).json()
    assert staged["guidance_candidates"][0]["id"] == completed["candidate_id"]
    assert staged["clarifications"][0]["freshness"] == "stale"
    assert staged["clarifications"][1]["freshness"] == "current"
    assert staged["findings"][0]["evidence"][0]["mode"] == "recorded-public-guidance"
    assert client.get(path(obj, f"/issues/{register['id']}/client"), headers=headers).content == original
    reviewed = client.post(
        path(obj, f"/guidance/{completed['candidate_id']}/review"), headers=headers,
        json={"expected_revision": staged["revision"], "accept": True, "note": "Applicable to this recovery finding"},
    )
    assert reviewed.status_code == 200, reviewed.text
    assert reviewed.json()["findings"][0]["evidence"][0]["mode"] == "live-mcp"
    assert client.get(path(obj, f"/issues/{register['id']}/client"), headers=headers).content == original


def test_refresh_degraded_and_cancelled_jobs_never_stage_evidence(client, monkeypatch):
    headers = session(client)
    obj = approve(client, headers, sample(client, headers))
    refresh_path = path(obj, "/guidance/F-DR-01/refresh")
    first = client.post(refresh_path, headers=headers, json={"expected_revision": obj["revision"], "idempotency_key": "refresh-unavailable"})
    assert first.status_code == 202

    async def unavailable(_topic, *, live, refresh):
        assert live and refresh
        return ResearchResult(status="unavailable", reason="Learn MCP connection failed")

    monkeypatch.setattr(job_module, "research", unavailable)
    assert tick(client.app.state.service.db)
    status = client.get(path(obj, f"/jobs/{first.json()['id']}"), headers=headers).json()
    assert status["state"] == "completed"
    assert status["research_status"] == "unavailable"
    assert status["candidate_id"] is None
    current = client.get(path(obj), headers=headers).json()
    assert current["guidance_candidates"] == []
    assert current["clarifications"][0]["review_state"] == "approved"
    second = client.post(refresh_path, headers=headers, json={"expected_revision": current["revision"], "idempotency_key": "refresh-cancelled"})
    assert second.status_code == 202
    job_id = second.json()["id"]
    cancelled = client.post(path(obj, f"/jobs/{job_id}/cancel"), headers=headers)
    assert cancelled.status_code == 200
    assert cancelled.json()["state"] == "cancelled"
    assert not tick(client.app.state.service.db)
    assert client.get(path(obj), headers=headers).json()["guidance_candidates"] == []


def test_refresh_rechecks_revision_before_network_call(client, monkeypatch):
    headers = session(client)
    obj = sample(client, headers)
    requested = client.post(
        path(obj, "/guidance/F-DR-01/refresh"), headers=headers,
        json={"expected_revision": obj["revision"], "idempotency_key": "stale-refresh"},
    )
    assert requested.status_code == 202
    current = client.get(path(obj), headers=headers).json()
    changed = client.post(
        path(obj, "/sample-amendment"), headers=headers,
        json={"expected_revision": current["revision"]},
    )
    assert changed.status_code == 200

    async def should_not_fetch(*_args, **_kwargs):
        raise AssertionError("Stale refresh must not call Learn")

    monkeypatch.setattr(job_module, "research", should_not_fetch)
    assert tick(client.app.state.service.db)
    status = client.get(path(obj, f"/jobs/{requested.json()['id']}"), headers=headers).json()
    assert status["state"] == "failed"
    assert client.get(path(obj), headers=headers).json()["guidance_candidates"] == []


def test_inflight_cancel_fences_public_result_from_opportunity(client, monkeypatch):
    headers = session(client)
    obj = approve(client, headers, sample(client, headers))
    requested = client.post(
        path(obj, "/guidance/F-DR-01/refresh"), headers=headers,
        json={"expected_revision": obj["revision"], "idempotency_key": "inflight-cancel"},
    )
    assert requested.status_code == 202
    job_id = requested.json()["id"]

    async def cancel_during_fetch(_topic, *, live, refresh):
        assert live and refresh
        cancelled = client.post(path(obj, f"/jobs/{job_id}/cancel"), headers=headers)
        assert cancelled.status_code == 200
        return live_recovery_result()

    monkeypatch.setattr(job_module, "research", cancel_during_fetch)
    assert tick(client.app.state.service.db)
    status = client.get(path(obj, f"/jobs/{job_id}"), headers=headers).json()
    assert status["state"] == "cancelled"
    current = client.get(path(obj), headers=headers).json()
    assert current["guidance_candidates"] == []
    assert current["clarifications"][0]["review_state"] == "approved"


def test_refresh_rejects_wrong_public_section_before_staging(client, monkeypatch):
    headers = session(client)
    obj = approve(client, headers, sample(client, headers))
    requested = client.post(
        path(obj, "/guidance/F-DR-01/refresh"), headers=headers,
        json={"expected_revision": obj["revision"], "idempotency_key": "invalid-section"},
    )
    assert requested.status_code == 202

    async def invalid_section(_topic, *, live, refresh):
        assert live and refresh
        result = live_recovery_result()
        result.evidence.section = "Unrelated section"
        return result

    monkeypatch.setattr(job_module, "research", invalid_section)
    assert tick(client.app.state.service.db)
    status = client.get(path(obj, f"/jobs/{requested.json()['id']}"), headers=headers).json()
    assert status["state"] == "failed"
    current = client.get(path(obj), headers=headers).json()
    assert current["guidance_candidates"] == []
    assert current["clarifications"][0]["review_state"] == "approved"


def test_public_guidance_candidate_requires_review_and_only_stales_dependents(client):
    headers, outsider = session(client), session(client)
    obj = sample(client, headers)
    obj = approve(client, headers, obj)
    obj = approve(client, headers, obj, 1)
    register = issue(client, headers, obj)
    issued = client.get(path(obj, f"/issues/{register['id']}/client"), headers=headers).content
    unaffected = obj["clarifications"][1]
    svc = client.app.state.service
    tenant = svc.authenticate(headers["Authorization"][7:])
    staged = svc.stage_guidance(tenant, obj["id"], "F-DR-01", live_recovery_result())
    assert staged.clarifications[0].freshness == "stale"
    assert staged.clarifications[0].approval is None
    assert len(staged.clarifications[0].approval_history) == 1
    assert staged.clarifications[1].model_dump(mode="json") == unaffected
    assert staged.decisions[1].freshness == "current"
    assert staged.findings[0].evidence[0].mode == "recorded-public-guidance"
    assert client.get(path(obj, "/exports/preview"), headers=headers).json()["rows"][0]["reference"] == "Q-AI-01"
    assert client.get(path(obj, f"/issues/{register['id']}/client"), headers=headers).content == issued


    candidate = staged.guidance_candidates[0]
    duplicate = svc.stage_guidance(tenant, obj["id"], "F-DR-01", live_recovery_result())
    assert duplicate.revision == staged.revision
    assert len(duplicate.guidance_candidates) == 1
    review_path = path(obj, f"/guidance/{candidate.id}/review")
    payload = {"expected_revision": staged.revision, "accept": True, "note": "Applicable recovery guidance for this finding"}
    assert client.post(review_path, headers=outsider, json=payload).status_code == 404
    assert client.post(review_path, headers=headers, json={**payload, "expected_revision": obj["revision"]}).status_code == 409
    saved = client.patch(
        path(obj, "/clarifications/Q-DR-01"), headers=headers,
        json={
            "expected_revision": staged.clarifications[0].revision,
            "question": staged.clarifications[0].question,
            "owner": staged.clarifications[0].owner,
            "rationale": staged.clarifications[0].rationale,
            "disposition": "ask-client",
        },
    ).json()
    assert saved["clarifications"][0]["freshness"] == "stale"
    assert client.post(
        path(obj, "/clarifications/Q-DR-01/approve"), headers=headers,
        json={
            "expected_revision": saved["clarifications"][0]["revision"],
            "evidence_digest": saved["clarifications"][0]["evidence_digest"],
        },
    ).status_code == 409
    payload["expected_revision"] = saved["revision"]
    reviewed = client.post(review_path, headers=headers, json=payload)
    assert reviewed.status_code == 200, reviewed.text
    after = reviewed.json()
    assert after["guidance_candidates"][0]["state"] == "accepted"
    assert after["findings"][0]["evidence"][0]["mode"] == "live-mcp"
    assert after["findings"][0]["evidence_history"][0]["mode"] == "recorded-public-guidance"
    assert after["clarifications"][0]["freshness"] == "stale"
    assert after["clarifications"][1] == unaffected
    assert client.get(path(obj, f"/issues/{register['id']}/client"), headers=headers).content == issued


def test_rejected_guidance_keeps_existing_evidence_and_can_be_reapproved(client):
    headers = session(client)
    obj = approve(client, headers, sample(client, headers))
    svc = client.app.state.service
    tenant = svc.authenticate(headers["Authorization"][7:])
    staged = svc.stage_guidance(tenant, obj["id"], "F-DR-01", live_recovery_result())
    candidate = staged.guidance_candidates[0]
    response = client.post(
        path(obj, f"/guidance/{candidate.id}/review"), headers=headers,
        json={"expected_revision": staged.revision, "accept": False, "note": "Not applicable to this bid scope"},
    )
    assert response.status_code == 200
    reviewed = response.json()
    assert reviewed["guidance_candidates"][0]["state"] == "rejected"
    assert reviewed["findings"][0]["evidence"][0]["mode"] == "recorded-public-guidance"
    assert reviewed["clarifications"][0]["freshness"] == "stale"
    assert client.post(
        path(obj, f"/guidance/{candidate.id}/review"), headers=headers,
        json={"expected_revision": reviewed["revision"], "accept": True, "note": "Changed mind later"},
    ).status_code == 409
    item = reviewed["clarifications"][0]
    edited = client.patch(
        path(obj, f"/clarifications/{item['id']}"), headers=headers,
        json={
            "expected_revision": item["revision"],
            "question": item["question"],
            "owner": item["owner"],
            "rationale": item["rationale"],
            "disposition": item["disposition"],
        },
    ).json()
    assert edited["clarifications"][0]["freshness"] == "current"
    assert approve(client, headers, edited)["clarifications"][0]["review_state"] == "approved"


def approve(client, headers, obj, index=0):
    q = obj["clarifications"][index]
    response = client.post(
        path(obj, f"/clarifications/{q['id']}/approve"),
        headers=headers,
        json={"expected_revision": q["revision"], "evidence_digest": q["evidence_digest"]},
    )
    assert response.status_code == 200, response.text
    return response.json()


def issue(client, headers, obj):
    response = client.post(
        path(obj, "/issues"),
        headers=headers,
        json={"expected_revision": obj["revision"], "idempotency_key": "fixture-issue-001"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def answer(client, headers, obj, fields, **extra):
    q = obj["clarifications"][0]
    return client.post(
        path(obj, f"/clarifications/{q['id']}/answers"),
        headers=headers,
        json={
            "expected_revision": q["revision"],
            "response": "Synthetic response",
            "source": "Synthetic response 1",
            "received_on": "2026-12-19",
            "supplied_fields": fields,
            **extra,
        },
    )


def test_complete_fixture_cycle(client):
    headers = session(client)
    obj = sample(client, headers)
    assert len(obj["requirements"]) == 4
    assert len(obj["clarifications"]) == 3
    assert "NET-01" in obj["suppressed"][0]
    assert "1 Gbps" in obj["suppressed"][0]
    assert all(f["requirement_id"] != "NET-01" for f in obj["findings"])
    req = obj["requirements"][0]
    doc = client.get(path(obj, "/documents/rfp.md"), headers=headers).json()
    assert req["anchor"]["excerpt"] == doc["content"].splitlines()[req["anchor"]["line"] - 1]
    obj = approve(client, headers, obj)
    obj = approve(client, headers, obj, 1)
    unaffected = obj["clarifications"][1]
    preview = client.get(path(obj, "/exports/preview"), headers=headers).json()
    assert len(preview["rows"]) == 2
    register = issue(client, headers, obj)
    assert issue(client, headers, obj) == register  # Retry returns the original issue.
    url = path(obj, f"/issues/{register['id']}/client")
    before = client.get(url, headers=headers).content
    with ZipFile(BytesIO(before)) as archive:
        xml = "\n".join(archive.read(name).decode() for name in archive.namelist())
    for private in [
        "INTERNAL",
        "Lead architect",
        "Data specialist",
        "Internal review",
        "reviewer",
        headers["Authorization"][7:],
    ]:
        assert private not in xml
    workbook = load_workbook(BytesIO(before), data_only=False)
    assert workbook.sheetnames == ["Client clarifications"]
    assert workbook.active.max_row == 3
    for row in workbook.active:
        for cell in row:
            assert cell.data_type != "f" and cell.comment is None and cell.hyperlink is None
    response = answer(client, headers, obj, {"rto": "4 hours"})
    assert response.status_code == 200, response.text
    changed = response.json()
    assert changed["clarifications"][0]["answer_state"] == "partial"
    assert changed["clarifications"][0]["freshness"] == "stale"
    assert changed["clarifications"][1] == unaffected
    assert changed["decisions"][0]["freshness"] == "stale"
    assert changed["decisions"][1]["freshness"] == "current"
    assert "rpo" in changed["decisions"][0]["proposed_change"]
    assert client.get(url, headers=headers).content == before
    assert (
        client.get(path(obj, "/exports/preview"), headers=headers).json()["rows"][0]["reference"]
        == unaffected["id"]
    )
    assert (
        client.get(path(obj, f"/issues/{register['id']}/internal"), headers=headers).content
        != before
    )


def test_scoped_authorization_for_every_resource(client):
    owner, outsider = session(client), session(client)
    obj = approve(client, owner, sample(client, owner))
    register = issue(client, owner, obj)
    for suffix in [
        "",
        "/documents/rfp.md",
        f"/jobs/{obj['job_id']}",
        "/exports/preview",
        f"/issues/{register['id']}/client",
        f"/issues/{register['id']}/internal",
    ]:
        assert client.get(path(obj, suffix), headers=outsider).status_code == 404
        assert client.get(path(obj, suffix)).status_code == 401
    assert (
        client.post(
            path(obj, "/clarifications/Q-DR-01/approve"),
            headers=outsider,
            json={
                "expected_revision": 1,
                "evidence_digest": obj["clarifications"][0]["evidence_digest"],
            },
        ).status_code
        == 404
    )
    assert (
        client.post(
            path(obj, "/issues"),
            headers=outsider,
            json={"expected_revision": obj["revision"], "idempotency_key": "outsider-001"},
        ).status_code
        == 404
    )
    assert answer(client, outsider, obj, {"rto": "4 hours"}).status_code == 404
    other = sample(client, owner)
    assert client.get(path(other, f"/jobs/{obj['job_id']}"), headers=owner).status_code == 404
    assert (
        client.get(path(other, f"/issues/{register['id']}/internal"), headers=owner).status_code
        == 404
    )


def test_edit_and_stale_tab_cannot_approve_or_issue(client):
    headers = session(client)
    obj = approve(client, headers, sample(client, headers))
    q = obj["clarifications"][0]
    edited = client.patch(
        path(obj, f"/clarifications/{q['id']}"),
        headers=headers,
        json={
            "expected_revision": 1,
            "question": q["question"] + " Please confirm.",
            "owner": q["owner"],
            "rationale": "INTERNAL revised rationale",
            "disposition": "ask-client",
        },
    )
    assert edited.status_code == 200
    assert edited.json()["clarifications"][0]["approval"] is None
    assert len(edited.json()["clarifications"][0]["approval_history"]) == 1
    assert (
        client.post(
            path(obj, f"/clarifications/{q['id']}/approve"),
            headers=headers,
            json={"expected_revision": 1, "evidence_digest": q["evidence_digest"]},
        ).status_code
        == 409
    )
    assert (
        client.post(
            path(obj, "/issues"),
            headers=headers,
            json={"expected_revision": obj["revision"], "idempotency_key": "old-preview-001"},
        ).status_code
        == 409
    )
    assert client.get(path(obj, "/exports/preview"), headers=headers).json()["rows"] == []


@pytest.mark.parametrize("disposition", ["assume", "defer", "dismiss", "internal-decision"])
def test_non_client_dispositions_never_export(client, disposition):
    headers = session(client)
    obj = sample(client, headers)
    q = obj["clarifications"][0]
    obj = client.patch(
        path(obj, f"/clarifications/{q['id']}"),
        headers=headers,
        json={
            "expected_revision": 1,
            "question": q["question"],
            "owner": q["owner"],
            "rationale": "Internal-only decision",
            "disposition": disposition,
        },
    ).json()
    obj = approve(client, headers, obj)
    assert client.get(path(obj, "/exports/preview"), headers=headers).json()["rows"] == []
    assert (
        client.post(
            path(obj, "/issues"),
            headers=headers,
            json={"expected_revision": obj["revision"], "idempotency_key": "no-eligible-001"},
        ).status_code
        == 409
    )


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({}, "unanswered"),
        ({"rto": "4 hours"}, "partial"),
        ({"rto": "4 hours", "rpo": "1 hour", "recovery_location": "approved region"}, "answered"),
    ],
)
def test_answer_classification(client, fields, expected):
    headers = session(client)
    obj = sample(client, headers)
    response = answer(client, headers, obj, fields)
    assert response.status_code == 200
    assert response.json()["clarifications"][0]["answer_state"] == expected
    assert all(d["status"] == "proposed" for d in response.json()["decisions"])


def test_conflicting_and_invalid_answers(client):
    headers = session(client)
    obj = sample(client, headers)
    assert answer(client, headers, obj, {"not_a_field": "value"}).status_code == 422
    assert answer(client, headers, obj, {"rto": ""}).status_code == 422
    assert answer(client, headers, obj, {}, received_on="2026-02-31").status_code == 422
    obj = answer(client, headers, obj, {"rto": "4 hours"}).json()
    conflict = answer(client, headers, obj, {"rto": "2 hours"}).json()
    assert conflict["clarifications"][0]["answer_state"] == "conflicting"
    assert conflict["clarifications"][0]["response_values"]["rto"] == "4 hours"


def test_amendment_is_targeted_and_uncertain_coverage_broadens(client):
    headers = session(client)
    obj = sample(client, headers)
    obj = approve(client, headers, obj)
    obj = approve(client, headers, obj, 1)
    old = obj["clarifications"][1]
    response = client.post(
        path(obj, "/sample-amendment"), headers=headers, json={"expected_revision": obj["revision"]}
    )
    assert response.status_code == 200
    obj = response.json()
    assert obj["requirements"][0]["revision"] == 2
    assert obj["clarifications"][0]["freshness"] == "stale"
    assert obj["clarifications"][1] == old
    svc = client.app.state.service
    tenant = svc.authenticate(headers["Authorization"][7:])
    with svc.db.transaction() as conn:
        aggregate = load_opportunity(conn, tenant, obj["id"])
        aggregate.dependency_coverage = "uncertain"
        save_opportunity(conn, tenant, aggregate)
    obj = answer(client, headers, obj, {"rpo": "1 hour"}).json()
    assert all(q["freshness"] == "stale" for q in obj["clarifications"])
    assert "uncertain" in obj["clarifications"][1]["stale_reason"]


def test_no_uploads_unknown_samples_oversize_or_expired_session(client):
    headers = session(client)
    obj = sample(client, headers)
    assert (
        client.post(path(obj, "/uploads"), headers=headers, content=b"%PDF private").status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/opportunities",
            headers=headers,
            json={"name": "test", "sample_id": "../../secret", "idempotency_key": "invalid-sample"},
        ).status_code
        == 422
    )
    assert (
        client.post("/api/v1/opportunities", headers=headers, content=b"x" * 65537).status_code
        == 413
    )
    with client.app.state.service.db.transaction() as conn:
        conn.execute(update(sessions).values(expires_at=time.time() - 1))
    assert client.get(path(obj), headers=headers).status_code == 401


def test_worker_resume_cancel_and_recovery_cap(client):
    headers = session(client)
    obj = client.post(
        "/api/v1/opportunities",
        headers=headers,
        json={"name": "Worker recovery", "idempotency_key": "worker-recovery"},
    ).json()
    db = client.app.state.service.db
    assert tick(db)
    job = client.get(path(obj, f"/jobs/{obj['job_id']}"), headers=headers).json()
    assert job["completed_stages"] == ["validate"]
    # Simulate a worker crash after acquiring a lease, before completing stage 2.
    with db.transaction() as conn:
        conn.execute(
            update(jobs)
            .where(jobs.c.id == obj["job_id"])
            .values(
                state="running", lease_token="dead-worker", lease_until=time.time() - 1, attempts=1
            )
        )
    assert tick(db)
    job = client.get(path(obj, f"/jobs/{obj['job_id']}"), headers=headers).json()
    assert job["completed_stages"] == ["validate", "extract"]
    response = client.post(path(obj, f"/jobs/{obj['job_id']}/cancel"), headers=headers)
    assert response.json()["state"] == "cancelled"
    assert not tick(db)
    obj2 = client.post(
        "/api/v1/opportunities",
        headers=headers,
        json={"name": "Capped recovery", "idempotency_key": "capped-recovery"},
    ).json()
    with db.transaction() as conn:
        conn.execute(
            update(jobs)
            .where(jobs.c.id == obj2["job_id"])
            .values(state="running", lease_token="dead-worker", lease_until=0, attempts=3)
        )
    assert not tick(db)
    assert (
        client.get(path(obj2, f"/jobs/{obj2['job_id']}"), headers=headers).json()["state"]
        == "failed"
    )


def test_concurrent_issue_does_not_duplicate_number(client):
    headers = session(client)
    obj = approve(client, headers, sample(client, headers))

    def send(key):
        return client.post(
            path(obj, "/issues"),
            headers=headers,
            json={"expected_revision": obj["revision"], "idempotency_key": key},
        ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(send, ["concurrent-first", "concurrent-second"]))
    assert sorted(codes) == [201, 409]
    assert len(client.get(path(obj), headers=headers).json()["issues"]) == 1
    with client.app.state.service.db.transaction() as conn:
        assert conn.execute(select(jobs)).mappings().first()["state"] == "completed"
