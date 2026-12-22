# Integration inventory — 2026-12-22

| Capability | Available now | Application state / next proof |
|---|---|---|
| Microsoft Learn MCP for development and backend | Development search/fetch worked. The opt-in backend adapter using locked MCP 1.30.0 completed public smoke checks on 2026-12-20; a live isolated request-to-worker job also staged one awaiting-review candidate in two search/fetch calls. | Fixture analysis still uses recorded guidance marked `unverified-runtime`. An explicit workbench action queues a bounded public refresh and a source-validated result becomes a review candidate. Reviewer actions passed mocked integration tests; live human applicability and semantic quality remain unverified. |
| GitHub | Repository source and static Pages preview are published | No runtime dependency for private mode; no client data sent to GitHub |
| Playwright/Chromium | Local browser runner and Chromium available | Fixture browser journey exercised; see status for result |
| Document parsers | Synthetic Markdown grammar plus gated local private PDF/DOCX/XLSX text extraction | Bounded-file/archive intake and synthetic tests pass. OCR, parser stress review, private semantic analysis and LAN container validation remain open. No real client file was used. |
| Model provider | No configured or authorized provider | Fixture drafts only; live inference and semantic evaluation unverified |
| Database | Local SQLite migrations and PostgreSQL CI checks passed | Private mode uses a separate encrypted-content SQLite database. LAN Compose/Caddy is unverified locally; Docker is unavailable here. |
| Azure provisioning | No resource action needed | No billable resource created or deployment performed |

Only fixed generic service topics may go to public research. Default fixture analysis makes zero provider calls; the separate refresh action opts into a public Learn call. The backend smoke check used a public recovery query only; it did not send a bid pack or invoke a model provider.
