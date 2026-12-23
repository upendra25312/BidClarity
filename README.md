# BidClarity

BidClarity is a browser workbench for reviewing unresolved Azure bid decisions. Its default **synthetic fixture demo** selects a server-owned sample pack, extracts line anchors, drafts sample findings, supports human review, issues a client-safe Excel register, and records a partial answer. A separate gated local private mode accepts customer documents; the public demo does not.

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

## Laptop private workspace (experimental)

`BC_MODE=local_private` runs on the user's laptop at `http://127.0.0.1:3000/private`. Select or drop a customer project folder; supported PDF, DOCX and XLSX files are copied into an encrypted local SQLite database under ignored `.local/`. The original folder remains where it was. Team members can inspect extraction gaps, write questions against exact document excerpts, revise drafts, and have the project owner approve, preview and issue an immutable client XLSX register. The server binds issue to the preview digest. Adding a document stales approved questions for review. It makes **no model calls** and does not run the synthetic finding pipeline. The questions are human-written; the system does not semantically validate the bid or decide which questions are necessary.

Client permission, a protected encryption key and operator-created accounts are required for real files. On a new approved laptop, `npm run private:setup -- <username>` creates the local key and first account, then `npm run dev:private` starts the loopback app. The optional team LAN path requires trusted HTTPS and has not been validated on this workstation. See [private-mode setup](docs/private-mode.md). No real client document was used in development, and this is **not cleared for a client pilot** yet.
On native Windows, setup restricts the new key file before writing it, and private startup rejects inherited or unexpected read permissions. The application still needs an approved device backup, database directory and key recovery policy.
Native Windows startup also checks the `.local` directory and existing private SQLite files. The prepared Docker LAN path has a host preflight command in the [private-mode guide](docs/private-mode.md); Docker and team-device behavior remain unverified.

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

Fixture output demonstrates workflow mechanics only. The recorded Microsoft Learn excerpt is labeled as public guidance. The opt-in MCP adapter and the request-to-worker staging path have each passed a live public smoke; reviewer actions were tested with mocked research, and live semantic applicability remains unverified. A fetched excerpt is source-checked, then requires a human applicability decision; this is not semantic validation. The demo has expiring isolated sessions, no specialist roles, no arbitrary upload support, and no private authentication or retention policy. Do not enter customer information. The repository source is available under the [MIT License](LICENSE); dependencies retain their own licenses.

Read the [delivery plan](docs/BidClarity_Delivery_Plan.md), [execution brief](docs/BidClarity_RCTEF_Codex_Prompt.md), [repository map](docs/repository-structure.md), and [security guidance](SECURITY.md) before extending the application.
