"""Synthetic-only private boundary tests; never use actual client material."""

import os
import subprocess
import sys
from io import BytesIO

import pytest
from cryptography.fernet import Fernet
from docx import Document as WordDocument
from fastapi.testclient import TestClient
from openpyxl import Workbook, load_workbook
from pypdf import PdfWriter
from sqlalchemy import select

import bidclarity.core.settings as settings_module
from bidclarity.application.private_questions import PrivateQuestions, safe_cell
from bidclarity.application.private_vault import PrivateVault
from bidclarity.core.settings import Settings
from bidclarity.core.windows_key_acl import (
    prepare_private_directory,
    restrict_new_key,
    validate_windows_key_acl,
    validate_windows_private_data_file,
    validate_windows_private_directory,
)
from bidclarity.main import create_app
from bidclarity.parsers import private_pack
from bidclarity.persistence.database import Database, metadata, private_documents


@pytest.fixture
def private_client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings_module, "ROOT", tmp_path)
    prepare_private_directory(tmp_path / ".local")
    key_path = tmp_path / "private.key"
    key_path.write_text(Fernet.generate_key().decode(), encoding="utf-8")
    restrict_new_key(key_path)
    settings = Settings(
        mode="local_private",
        private_processing_approved=True,
        private_encryption_key_file=str(key_path),
        private_hostname="testserver",
    )
    db = Database(f"sqlite:///{(tmp_path / 'private.db').as_posix()}")
    metadata.create_all(db.engine)
    vault = PrivateVault(db, settings)
    vault.add_user("architect", "synthetic-password-architect")
    vault.add_user("reviewer", "synthetic-password-reviewer")
    vault.add_user("outsider", "synthetic-password-outsider")
    app = create_app(settings)
    app.state.vault = vault
    app.state.private_questions = PrivateQuestions(vault)
    with TestClient(app, headers={"x-forwarded-proto": "https"}) as client:
        yield client, db
    db.engine.dispose()


def login(client: TestClient, username: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/private/login",
        json={"username": username, "password": f"synthetic-password-{username}"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def synthetic_docx() -> bytes:
    doc = WordDocument()
    doc.add_paragraph("[DR-01] Synthetic client requires disaster recovery.")
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


def test_private_auth_membership_encryption_and_deletion(private_client):
    client, db = private_client
    owner = login(client, "architect")
    reviewer = login(client, "reviewer")
    outsider = login(client, "outsider")
    project = client.post(
        "/api/v1/private/projects", headers=owner, json={"name": "Synthetic project A"}
    ).json()
    url = f"/api/v1/private/projects/{project['id']}/documents"
    assert client.get(url, headers=outsider).status_code == 404
    response = client.post(
        url,
        headers={
            **owner,
            "Content-Type": "application/octet-stream",
            "X-Document-Name": "synthetic.docx",
        },
        content=synthetic_docx(),
    )
    assert response.status_code == 201
    item = response.json()
    with db.transaction() as conn:
        row = conn.execute(select(private_documents)).mappings().one()
        assert b"Synthetic client" not in row["encrypted_original"]
        assert b"Synthetic client" not in row["encrypted_text"]
        assert b"synthetic.docx" not in row["encrypted_name"]
    assert client.get(f"{url}/{item['id']}", headers=outsider).status_code == 404
    assert client.get(f"{url}/{item['id']}", headers=reviewer).status_code == 404
    assert (
        client.post(
            f"/api/v1/private/projects/{project['id']}/members",
            headers=owner,
            json={"username": "reviewer"},
        ).status_code
        == 204
    )
    assert "Synthetic client" in client.get(f"{url}/{item['id']}", headers=reviewer).json()["text"]
    assert client.delete(f"{url}/{item['id']}", headers=reviewer).status_code == 403
    assert client.delete(f"{url}/{item['id']}", headers=owner).status_code == 204
    assert client.get(f"{url}/{item['id']}", headers=owner).status_code == 404
    assert client.get(f"{url}/{item['id']}/original", headers=reviewer).status_code == 404


def test_private_upload_rejects_malformed_and_formula_content(private_client):
    client, _ = private_client
    owner = login(client, "architect")
    project = client.post(
        "/api/v1/private/projects", headers=owner, json={"name": "Synthetic project B"}
    ).json()
    url = f"/api/v1/private/projects/{project['id']}/documents"
    base = {**owner, "Content-Type": "application/octet-stream", "X-Document-Name": "sample.pdf"}
    assert client.post(url, headers=base, content=b"not a PDF").status_code == 422
    assert (
        client.post(
            url, headers={**base, "X-Document-Name": "../secret.pdf"}, content=b"%PDF-bad"
        ).status_code
        == 422
    )
    assert client.post(url, headers=base, content=b"a" * (8 * 1024 * 1024 + 1)).status_code == 413
    book = Workbook()
    book.active["A1"] = "Synthetic note"
    book.active["A2"] = '=HYPERLINK("https://invalid.example")'
    stream = BytesIO()
    book.save(stream)
    response = client.post(
        url, headers={**base, "X-Document-Name": "sample.xlsx"}, content=stream.getvalue()
    )
    assert response.status_code == 201
    assert response.json()["extraction_status"] == "partial"
    assert "formula not processed" in response.json()["unprocessed"][0]
    text = client.get(f"{url}/{response.json()['id']}", headers=owner).json()["text"]
    assert "Synthetic note" in text
    assert "HYPERLINK" not in text
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    pdf = BytesIO()
    writer.write(pdf)
    scanned = client.post(url, headers=base, content=pdf.getvalue())
    assert scanned.status_code == 201
    assert scanned.json()["extraction_status"] == "partial"
    assert "OCR is unavailable" in scanned.json()["unprocessed"][0]


def test_private_mode_fails_closed_without_policy_and_rejects_wrong_host(private_client):
    client, _ = private_client
    with pytest.raises(ValueError, match="policy approval"):
        Settings(mode="local_private", private_encryption_key=Fernet.generate_key().decode())
    with pytest.raises(ValueError, match="key file"):
        Settings(
            mode="local_private",
            private_processing_approved=True,
            private_encryption_key=Fernet.generate_key().decode(),
        )
    assert client.post("/api/v1/sessions").status_code == 404
    assert client.get("/api/v1/private/health", headers={"host": "evil.example"}).status_code == 403
    assert (
        client.get("/api/v1/private/health", headers={"x-forwarded-proto": "http"}).status_code
        == 403
    )
    for _ in range(5):
        assert (
            client.post(
                "/api/v1/private/login",
                json={"username": "architect", "password": "wrong-password"},
            ).status_code
            == 401
        )
    assert (
        client.post(
            "/api/v1/private/login", json={"username": "architect", "password": "wrong-password"}
        ).status_code
        == 429
    )


def test_private_relative_key_file_resolves_from_repository_root(tmp_path, monkeypatch):
    key = Fernet.generate_key().decode()
    key_path = tmp_path / "private.key"
    key_path.write_text(key, encoding="utf-8")
    restrict_new_key(key_path)
    monkeypatch.setattr(settings_module, "ROOT", tmp_path)
    settings = Settings(
        mode="local_private",
        private_processing_approved=True,
        private_encryption_key_file="private.key",
    )
    assert settings.private_encryption_key == key


@pytest.mark.skipif(os.name != "nt", reason="Windows file ACL API")
def test_windows_generated_key_rejects_unexpected_readers(tmp_path, monkeypatch):
    from bidclarity import private_admin

    inherited = tmp_path / "inherited.key"
    inherited.write_text(Fernet.generate_key().decode(), encoding="utf-8")
    with pytest.raises(ValueError, match="permissions"):
        validate_windows_key_acl(inherited)

    monkeypatch.setattr(private_admin, "ROOT", tmp_path)
    monkeypatch.setattr(settings_module, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["private_admin", "generate-key"])
    private_admin.main()
    key_path = tmp_path / ".local" / "private.key"
    validate_windows_key_acl(key_path)
    settings = Settings(
        mode="local_private",
        private_processing_approved=True,
        private_encryption_key_file=".local/private.key",
    )
    assert settings.private_encryption_key

    changed = subprocess.run(
        ["icacls", str(key_path), "/grant", "*S-1-1-0:(R)"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert changed.returncode == 0, changed.stderr
    with pytest.raises(ValueError, match="permissions"):
        Settings(
            mode="local_private",
            private_processing_approved=True,
            private_encryption_key_file=".local/private.key",
        )


@pytest.mark.skipif(os.name != "nt", reason="Windows file ACL API")
def test_windows_private_directory_and_database_acl_preflight(tmp_path, monkeypatch):
    from bidclarity import private_admin

    existing = tmp_path / "existing"
    existing.mkdir()
    (existing / "preserve.txt").write_text("synthetic", encoding="utf-8")
    with pytest.raises(ValueError, match="existing content"):
        prepare_private_directory(existing)
    assert (existing / "preserve.txt").read_text(encoding="utf-8") == "synthetic"

    root = tmp_path / "new-install"
    root.mkdir()
    monkeypatch.setattr(private_admin, "ROOT", root)
    monkeypatch.setattr(settings_module, "ROOT", root)
    monkeypatch.setattr(sys, "argv", ["private_admin", "generate-key"])
    private_admin.main()
    local = root / ".local"
    validate_windows_private_directory(local)
    settings = Settings(
        mode="local_private",
        private_processing_approved=True,
        private_encryption_key_file=".local/private.key",
    )
    database = local / "bidclarity-private.db"
    database.write_bytes(b"synthetic database placeholder")
    wal = local / "bidclarity-private.db-wal"
    wal.write_bytes(b"synthetic WAL placeholder")
    validate_windows_private_data_file(database)
    validate_windows_private_data_file(wal)
    assert settings.db_url().endswith("bidclarity-private.db")

    monkeypatch.setattr(sys, "argv", ["private_admin", "prepare-lan-host"])
    private_admin.main()
    host_data = local / "private-data"
    validate_windows_private_directory(host_data)
    host_database = host_data / "bidclarity-private.db"
    host_database.write_bytes(b"synthetic host database placeholder")
    changed = subprocess.run(
        ["icacls", str(host_database), "/grant", "*S-1-1-0:(R)"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert changed.returncode == 0, changed.stderr
    with pytest.raises(ValueError, match="permissions"):
        private_admin.main()

    changed = subprocess.run(
        ["icacls", str(database), "/grant", "*S-1-1-0:(R)"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert changed.returncode == 0, changed.stderr
    with pytest.raises(ValueError, match="permissions"):
        settings.db_url()


def test_private_client_workbook_text_escapes_formula_prefixes():
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet["A1"] = safe_cell('=HYPERLINK("https://invalid.example")')
    stream = BytesIO()
    book.save(stream)
    reopened = load_workbook(BytesIO(stream.getvalue()))
    cell = reopened.active["A1"]
    assert cell.data_type == "s"
    assert cell.value.startswith("'")


def test_private_parser_timeout_rejects_upload_without_storage(private_client, monkeypatch):
    spawned = []

    class HungParser:
        def __init__(self, _args, **kwargs):
            assert not any(key.startswith("BC_") for key in kwargs["env"])
            self.stopped = False
            self.calls = 0
            spawned.append(self)

        def communicate(self, _data=None, timeout=None):
            self.calls += 1
            if self.calls == 1:
                raise subprocess.TimeoutExpired("parser", timeout)
            return b"", b""

        def kill(self):
            self.stopped = True

    monkeypatch.setattr(private_pack.subprocess, "Popen", HungParser)
    client, _ = private_client
    owner = login(client, "architect")
    project = client.post(
        "/api/v1/private/projects", headers=owner, json={"name": "Synthetic parser test"}
    ).json()
    url = f"/api/v1/private/projects/{project['id']}/documents"
    response = client.post(
        url,
        headers={
            **owner,
            "Content-Type": "application/octet-stream",
            "X-Document-Name": "scope.docx",
        },
        content=synthetic_docx(),
    )
    assert response.status_code == 422
    assert "timed out" in response.json()["detail"]
    assert spawned[0].stopped
    assert client.get(url, headers=owner).json() == []


@pytest.mark.skipif(os.name != "nt", reason="Windows Job Object API")
def test_windows_parser_job_rejects_memory_over_limit():
    script = (
        "from bidclarity.parsers.windows_job import install_memory_limit\n"
        "install_memory_limit(128 * 1024 * 1024)\n"
        "print('installed', flush=True)\n"
        "try:\n"
        "    data = bytearray(256 * 1024 * 1024)\n"
        "except MemoryError:\n"
        "    print('blocked', flush=True)\n"
        "else:\n"
        "    print('escaped', flush=True)\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, timeout=10, check=False
    )
    assert "installed" in result.stdout, result.stderr
    assert "escaped" not in result.stdout
    assert "blocked" in result.stdout or result.returncode != 0


def test_private_folder_sources_question_revision_and_immutable_issue(private_client):
    client, _ = private_client
    owner = login(client, "architect")
    reviewer = login(client, "reviewer")
    outsider = login(client, "outsider")
    project = client.post(
        "/api/v1/private/projects", headers=owner, json={"name": "Synthetic London migration"}
    ).json()
    base = f"/api/v1/private/projects/{project['id']}"
    document = client.post(
        f"{base}/documents",
        headers={
            **owner,
            "Content-Type": "application/octet-stream",
            "X-Document-Name": "Customer-X/RFP/scope.docx",
        },
        content=synthetic_docx(),
    )
    assert document.status_code == 201
    doc_id = document.json()["id"]
    assert (
        client.post(
            f"{base}/documents",
            headers={
                **owner,
                "Content-Type": "application/octet-stream",
                "X-Document-Name": "../scope.docx",
            },
            content=synthetic_docx(),
        ).status_code
        == 422
    )
    assert (
        client.get(f"{base}/documents/{doc_id}/original", headers=owner).headers[
            "content-disposition"
        ]
        == 'attachment; filename="scope.docx"'
    )
    assert (
        client.post(f"{base}/members", headers=owner, json={"username": "reviewer"}).status_code
        == 204
    )
    draft = client.post(
        f"{base}/questions",
        headers=reviewer,
        json={
            "document_id": doc_id,
            "excerpt": "Synthetic client requires disaster recovery.",
            "question": "Please confirm the RTO and RPO for each migrated workload.",
            "impact": "Recovery design and capacity",
        },
    )
    assert draft.status_code == 201
    question_id = draft.json()["id"]
    assert client.get(f"{base}/questions", headers=outsider).status_code == 404
    assert (
        client.post(
            f"{base}/questions",
            headers=owner,
            json={
                "document_id": doc_id,
                "excerpt": "Not in the source document",
                "question": "Please confirm the recovery location.",
                "impact": "Recovery architecture",
            },
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"{base}/questions/{question_id}/approve",
            headers=reviewer,
            json={"expected_revision": 1},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"{base}/questions/{question_id}/approve", headers=owner, json={"expected_revision": 1}
        ).status_code
        == 200
    )
    assert client.get(f"{base}/issues/preview", headers=reviewer).status_code == 403
    preview = client.get(f"{base}/issues/preview", headers=owner)
    assert preview.status_code == 200
    assert preview.json()["rows"][0]["source_document"] == "scope.docx"
    issued = client.post(
        f"{base}/issues", headers=owner, json={"preview_digest": preview.json()["digest"]}
    )
    assert issued.status_code == 201
    issue_id = issued.json()["id"]
    original = client.get(f"{base}/issues/{issue_id}/workbook", headers=owner).content
    book = load_workbook(BytesIO(original))
    sheet = book.active
    assert sheet is not None
    assert sheet["B2"].value == "Please confirm the RTO and RPO for each migrated workload."
    assert "Recovery design" not in original.decode("latin-1")
    book.close()
    revised = client.put(
        f"{base}/questions/{question_id}",
        headers=owner,
        json={
            "expected_revision": 1,
            "question": "Please confirm workload RTO, RPO and recovery region.",
            "impact": "Recovery design and capacity",
        },
    )
    assert revised.status_code == 200
    assert revised.json()["state"] == "draft"
    assert (
        client.post(
            f"{base}/questions/{question_id}/approve", headers=owner, json={"expected_revision": 1}
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"{base}/issues", headers=owner, json={"preview_digest": preview.json()["digest"]}
        ).status_code
        == 409
    )
    assert client.get(f"{base}/issues/{issue_id}/workbook", headers=owner).content == original
    assert client.delete(f"{base}/documents/{doc_id}", headers=owner).status_code == 204
    assert client.get(f"{base}/issues/{issue_id}/workbook", headers=owner).status_code == 404
    assert client.get(f"{base}/questions", headers=owner).json() == []
    assert client.delete(f"{base}", headers=owner).status_code == 204
    assert client.get(f"{base}/issues/{issue_id}/workbook", headers=owner).status_code == 404
