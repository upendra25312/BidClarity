# BidClarity

BidClarity is a browser workbench for reviewing unresolved Azure bid decisions. This repository currently runs a **synthetic fixture demo**: it selects a server-owned sample pack, extracts line anchors using a small Markdown grammar, drafts sample findings, supports human review, issues a client-safe Excel register, and records a partial answer with targeted stale marking. It does not perform live AI analysis or accept private documents.

## Public website

The [GitHub Pages website](https://upendra25312.github.io/BidClarity/) is a static introduction with an interactive, browser-only Harbor preview. It uses fixed synthetic text, has no API or worker connection, and does not accept uploads or save data. The preview CSV illustrates an issued snapshot; the full local app produces XLSX workbooks and enforces its checks server-side. GitHub Pages cannot run the backend, so use the local setup below for the complete fixture workflow.

## Local setup

Prerequisites: Node 24/npm 11, uv 0.13.8, Python 3.13 through uv, and Chromium installed through Playwright for browser tests. Docker Compose is optional for the PostgreSQL stack. On Windows PowerShell with script execution disabled, use `npm.cmd` and `uv.exe` instead of `npm`/`uv`.

```text
npm ci
uv sync --project services/backend --locked
npm run dev:local
```

If uv cannot write its normal cache, set `UV_CACHE_DIR` to a writable folder inside this checkout before `uv sync`. The local stack applies Alembic migrations, starts FastAPI at `127.0.0.1:8000`, the worker, and Next.js at `127.0.0.1:3000`. Open `http://127.0.0.1:3000/opportunities`, choose the Harbor sample, then inspect the source, approve a question, preview and issue the client workbook, and record the supplied partial answer. On the recovery finding, **Refresh public guidance** explicitly queues a Microsoft Learn request using a fixed generic topic. If it returns a checked source, record an applicability reason and accept or reject the candidate; dependent questions need a new review. The action requires public network access and never sends bid text. Use `npm run health:check` in another terminal. Stop the local stack with Ctrl+C.

`npm run dev` instead uses `compose.dev.yml` with PostgreSQL and requires Docker Compose. This workstation has not exercised that stack. `npm run demo:reset` clears only the default local SQLite fixture data; stop the worker first. The reset command refuses an explicit database URL.

## Private document intake (experimental)

`BC_MODE=local_private` is a separate, disabled-by-default mode for authenticated team accounts. It stores PDF, DOCX and XLSX originals and extracted text encrypted in an isolated local SQLite database, shows extraction gaps, scopes every document to a project membership, records metadata-only access events, and supports document/project deletion. It makes **no model calls**, does not run the fixture analysis pipeline, and does not yet draft findings or export private clarification registers. Do not treat extracted text as a complete or semantically validated reading of a bid pack.

The mode requires explicit client processing approval, a protected encryption key, operator-created accounts and trusted HTTPS for team access. `docs/private-mode.md` has setup and security limits. No real client document was used in development. The LAN Compose stack and certificate trust have not been tested on this workstation, so it is **not cleared for a client pilot** yet.

## Private document intake (experimental)

`BC_MODE=local_private` is a separate, disabled-by-default mode for authenticated team accounts. It stores PDF, DOCX and XLSX originals and extracted text encrypted in an isolated local SQLite database, shows extraction gaps, scopes every document to a project membership, records metadata-only access events, and supports document/project deletion. It makes **no model calls**, does not run the fixture analysis pipeline, and does not yet draft findings or export private clarification registers. Do not treat extracted text as a complete or semantically validated reading of a bid pack.

The mode requires explicit client processing approval, a protected encryption key, operator-created accounts and trusted HTTPS for team access. `docs/private-mode.md` has setup and security limits. No real client document was used in development. The LAN Compose stack and certificate trust have not been tested on this workstation, so it is **not cleared for a client pilot** yet.

## Checks

```text
npm run lint
npm run typecheck
npm run test
npm run rules:check
npm run evals:check
npm run contracts:check
npm run build
npm run test:e2e
node scripts/security-check.mjs
```

`test:e2e` starts its own isolated fixture services and local SQLite database. The browser test needs Chromium installed using `npx playwright install chromium`. Generated HTTP contracts come from the FastAPI schemas: use `npm run contracts:generate` after changing an API model. See [implementation status](docs/implementation-status.md) for actual local results and limitations.

`evals:check` validates six agent-authored synthetic draft packs, source-line anchors and provisional content hashes. It reports inventory counts only. The packs have not been independently reviewed or run through the Harbor-only application; no semantic quality score is available. See the [evaluation review sheet](evals/review-status.md) and [contamination record](evals/contamination.json).

`npm run research:smoke` prints recorded fixture guidance without network access. `npm run research:smoke -- --live` explicitly calls the public Microsoft Learn MCP endpoint with a fixed generic recovery query; it sends no bid content. The smoke command checks the adapter independently. Normal opportunity analysis remains fixture-only; the separate workbench refresh button opts into public research for one registered finding.
`npm run research:job-smoke` is a separate opt-in live check of the API request and background worker using a temporary synthetic SQLite database. It prints status only, stages any checked result as **awaiting review**, and exits nonzero when public research is unavailable. It does not accept guidance or change an issued workbook.
Successful public results are cached under ignored `.local/learn-cache` for 24 hours by default (`BC_LEARN_CACHE_TTL_SECONDS` can set 0–604800 seconds). The smoke command always refreshes; application code may reuse a fresh record. Expired or invalid cache records provide no evidence when the network is unavailable. A changed full-page hash is surfaced for review; it does not automatically alter an issued register.

## Boundaries

Fixture output demonstrates workflow mechanics only. The recorded Microsoft Learn excerpt is labeled as public guidance. The opt-in MCP adapter and the request-to-worker staging path have each passed a live public smoke; reviewer actions were tested with mocked research, and live semantic applicability remains unverified. A fetched excerpt is source-checked, then requires a human applicability decision; this is not semantic validation. The demo has expiring isolated sessions, no specialist roles, no arbitrary upload support, and no private authentication or retention policy. Do not enter customer information. No license has been selected; licensing is an owner decision.

Read the [delivery plan](docs/BidClarity_Delivery_Plan.md), [execution brief](docs/BidClarity_RCTEF_Codex_Prompt.md), [repository map](docs/repository-structure.md), and [security guidance](SECURITY.md) before extending the application.
