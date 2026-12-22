# ADR-0001: one web app and one API/worker package

Accepted for the first local synthetic milestone, 2026-12-19.

Use Next.js App Router/TypeScript and FastAPI/Python, root npm workspaces and
uv locks. Use SQLAlchemy with PostgreSQL in Compose, Alembic migrations and a
single worker with database leases. No broker, extra worker package or orchestrator.

Docker and PostgreSQL executables are absent on this workstation. Provide an
explicit SQLite local-fixture fallback to exercise the complete application without
provisioning services. The same migration and repository interfaces support both;
SQLite checks do not prove PostgreSQL locking or container behavior. CI additionally
uses PostgreSQL. Only local synthetic mode is enabled. This is an additive fallback,
not a replacement of the planned deployment database.

Next.js installation guidance requires Node >=20.9; available Node is 24.19.0.
Python's Windows launcher fails; use a workspace-local uv-managed Python 3.13.
Resolved versions and actual install results will be recorded after resolution.

References inspected: https://nextjs.org/docs/app/getting-started/installation and
https://fastapi.tiangolo.com/tutorial/bigger-applications/ .

No README, configuration, license, AGENTS.md or initial commit existed remotely
or locally. Specification files were copied byte-for-byte from the user attachments.
