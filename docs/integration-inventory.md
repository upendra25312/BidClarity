# Integration inventory — 2026-12-20

| Capability | Available now | Application state / next proof |
|---|---|---|
| Microsoft Learn MCP for development and backend | Development search/fetch worked. The opt-in backend adapter using locked MCP 1.30.0 completed public smoke checks on 2026-12-20; a live isolated request-to-worker job also staged one awaiting-review candidate in two search/fetch calls. | Fixture analysis still uses recorded guidance marked `unverified-runtime`. An explicit workbench action queues a bounded public refresh and a source-validated result becomes a review candidate. Reviewer actions passed mocked integration tests; live human applicability and semantic quality remain unverified. |
| GitHub connector | Read-only repo metadata, license files and commit heads returned for three public sources | No mutation, push or runtime dependency |
| Playwright/Chromium | Local browser runner and Chromium available | Fixture browser journey exercised; see status for result |
| Document parsers | Bounded synthetic Markdown grammar only | PDF/DOCX/XLSX/OCR and private uploads disabled; no real-document claim |
| Model provider | No configured or authorized provider | Fixture drafts only; live inference and semantic evaluation unverified |
| Database | Local SQLite and migrations available; PostgreSQL configured in Compose | Docker executable unavailable locally; CI PostgreSQL result not yet observed |
| Azure provisioning | No resource action needed | No billable resource created or deployment performed |

Only fixed generic service topics may go to public research. Default fixture analysis makes zero provider calls; the separate refresh action opts into a public Learn call. The backend smoke check used a public recovery query only; it did not send a bid pack or invoke a model provider.
