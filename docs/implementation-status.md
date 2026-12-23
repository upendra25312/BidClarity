# Implementation status

## Bootstrap — historical checkpoint (2026-12-19)

- Inspected empty `E:\BidClarity`; initial `git status` reported no repository.
- GitHub connector confirmed remote repository empty. Read both supplied documents
  in full; copied originals into `docs/`. No applicable pre-existing AGENTS.md found.
- Network-restricted clone failed once; approved network retry succeeded. Remote:
  `https://github.com/upendra25312/BidClarity.git`; unborn `main`, no user changes.
- Available: Git 2.55.0, Node 24.19.0, npm 11.17.0, uv 0.13.8, Azure CLI,
  GitHub connector, Microsoft Learn MCP. Docker/PostgreSQL CLI not found.
- Python Windows app launcher fails; uv default cache access denied. Use workspace
  cache and managed interpreter. npm registry access under sandbox also blocked.
- Microsoft Learn developer search and fetch succeeded for recovery objectives.
  This does not establish a backend runtime MCP connection or model integration.
- Current capable Codex model retained; exact picker selection/effort, tokens,
  billing and remaining allowance unavailable. No model switch, agents or paid calls.
- First implementation: root guardrails, specifications and ADR-0001.

At this checkpoint, locked dependencies, functional services, the sample journey,
security tests and browser verification were still pending. See the later checkpoint.

## Local fixture milestone — 2026-12-20

### Repository assessment and changes

- At the start of this turn, the checkout already contained an uncommitted Next.js 16.5.3 / React 19.3.1 web app, FastAPI backend and worker, Alembic migrations, `package-lock.json`, `uv.lock`, one Harbor fixture, generated OpenAPI/browser types, tests, Compose and CI. Git reported unborn `main`, no commits, all source files untracked, and remote `https://github.com/upendra25312/BidClarity.git`. No README or LICENSE existed. Existing files were preserved; no Git push or commit was made.
- Fixed the opportunity form lint error without changing its idempotency behavior. Gated review, answer, issue-preview and sample-amendment actions until the worker reports completion; the keyboard test now waits for that state. This closes the observed race where an early approval returned `Analysis must finish evidence validation before review or issue`.
- Added `scripts/security-check.mjs`, which CI already referenced. It checks repository-included paths and scans text for key patterns without printing any matching content. It is a bounded check, not a substitute for a hosted secret scanner.
- Changed `test:e2e` to launch, health-check and stop its local API/worker/web processes directly. The previous Playwright webServer wrapper left Windows processes open after tests; the corrected root command exits and cleans up. It uses a dedicated ignored SQLite fixture file.
- Added README, CONTRIBUTING, SECURITY, repository structure, integration inventory, coverage matrix, model routing and source registry records. No license was invented.
- Microsoft Learn MCP search and fetch returned official recovery-target guidance for a sanitized generic query. A second fetch confirmed the exact excerpt in the existing recorded sample guidance; it remains marked runtime-unverified. GitHub connector read-only inspection found MIT LICENSE files and commit heads for three candidate source repositories; two plan-listed MicrosoftDocs repository paths returned 404. No external source text or code was adopted into rules.

### Actual commands and results

| Command | Result |
|---|---|
| `npm.cmd ls --depth=0` | Passed; resolved Next.js 16.5.3, React 19.3.1, Playwright 1.66.1, TypeScript 5.9.3 and other locked packages. |
| `uv.exe sync --project services/backend --locked --offline` | First attempt failed because the default uv cache was inaccessible; passed after setting `UV_CACHE_DIR=E:\BidClarity\.cache\uv` and `UV_PYTHON_INSTALL_DIR=E:\BidClarity\.tools\python` (56 packages checked). |
| `npm.cmd run lint` | Passed after one formatting fix; Biome and Ruff clean. |
| `npm.cmd run typecheck` | Passed; TypeScript and mypy reported no issues in 18 backend source files. |
| `npm.cmd run test` | 22 backend tests passed; one Starlette `httpx` deprecation warning. Fixture behavior only. |
| `npm.cmd run rules:check` | Passed; four fixture rules and four fixture hashes validated. |
| `npm.cmd run contracts:check` | Passed; generated OpenAPI and browser types matched checked artifacts. |
| `npm.cmd run build` | Passed; optimized Next.js build and Python source/wheel artifacts built. |
| `npm.cmd run test:e2e` | Initially 2/3 browser tests passed; keyboard case exposed the worker-completion race. After the fix and runner cleanup, 3/3 Chromium tests passed: source/approval/export/partial-answer/stale path, keyboard/mobile/axe checks, and session isolation. |
| `npm.cmd run dev:local`, then `npm.cmd run health:check` | Local services started; health returned `status=ok`, `mode=fixture`, `database=sqlite`, `worker_ready=true`, `live_model=disabled`, `live_mcp=not-used-in-fixture-runs`. |
| `node scripts/security-check.mjs` | Passed; checked 92 repository files for private paths and key patterns. |
| `BC_DATABASE_URL=<nonlocal URL> npm.cmd run demo:reset` | Expected refusal: only the default named local SQLite fixture database may be reset. No data was deleted. |
| `npm.cmd audit --audit-level=high` | Could not reach npm's advisory endpoint in this restricted environment; no vulnerability result is claimed. |

### Limits and next dependencies

- Docker/PostgreSQL are unavailable on this workstation. Compose startup and PostgreSQL concurrency/migration behavior were not run here; CI is configured for PostgreSQL but has not been observed remotely. Fresh-checkout `npm ci` was not repeated after this assessment, so that path remains to be proven in CI or another clean checkout.
- The browser and backend tests demonstrate fixture mechanics, access controls and export safety for the implemented Harbor scenario. They do **not** establish semantic gap recall, Microsoft guidance applicability, broad Azure coverage, WCAG compliance, or human-reviewed accuracy. The required six-pack held-out reference set, manual baseline, live MCP/model adapters and live smoke/evaluation results are still absent.
- The fixture uses bounded Markdown text and rejects arbitrary uploads. PDF/DOCX/XLSX/OCR, private authentication, approved model processing, retention/deletion, production storage and deployment remain unimplemented. Do not enter private bid material.
- No development model switch occurred. Current environment identifies GPT-6; picker effort, tokens, credits and billing telemetry were unavailable. No paid provider was called, billable resource created, deployment made or changes pushed.
- Next independent milestone: add a supported runtime Learn MCP adapter and stronger document/evidence contracts, then assemble human-reviewed development/held-out synthetic packs. Live provider use and any private/published mode require the separate approvals and gates in the delivery plan. Licensing remains an owner decision.

## Public research adapter and evidence gate — 2026-12-20

- Created and updated root `TODO.md` and `CLAUDE.md` as the active task list and handoff. Existing `AGENTS.md` and both specifications were preserved. The repository remains uncommitted and unpushed.
- Added `integrations/learn.py` using the installed MCP 1.30.0 SDK. Only the registered `recovery-objectives` topic can be sent to public Learn research; the caller cannot pass a bid excerpt or arbitrary URL. The adapter discovers current tools, validates their arguments against returned schemas, searches, fetches an allowed Learn page, and verifies the exact source excerpt. It returns explicit fixture, source-validated, partial or unavailable states with bounded calls and a 20-second overall timeout. It is not connected to opportunity analysis.
- Added `npm run research:smoke` (recorded fixture, no network) and `npm run research:smoke -- --live` (explicit public Learn connection). The default command returned `fixture`, `unverified-runtime`, and zero tool calls. The first live attempt in the restricted shell returned `unavailable` with zero calls. A read-only elevated retry succeeded: `source-validated`, two tool calls, exact excerpt on the official Learn recovery page. This verifies the adapter's single public research path, not semantic applicability or live analysis of bids.
- Expanded the generated `Evidence.mode` contract with `live-mcp`. Strengthened the fixture pipeline gate to check finding requirement revision, rule ID/version, complete search scope and equality with the approved recorded guidance. A forged guidance URL and unsupported rule version fail validation in a negative test. This is fixture source fidelity, not semantic validation.
- Updated README, repository map, integration inventory, coverage matrix, source registry and ADR-0002. Live evidence caching, freshness persistence, wider topics and use in the opportunity pipeline remain open.

### Checks after this change

| Command | Actual result |
|---|---|
| `npm.cmd run test` | 28 passed; one existing Starlette `httpx` deprecation warning. |
| `npm.cmd run lint` | Passed; Biome and Ruff clean. |
| `npm.cmd run typecheck` | Passed; TypeScript and mypy clean in 19 backend source files. |
| `npm.cmd run contracts:generate`, `npm.cmd run contracts:check` | Passed; OpenAPI and browser types regenerated from the schema and no drift remained. |
| `npm.cmd run rules:check` | Passed; four fixture rules and four hashes. |
| `npm.cmd run test:e2e` | 3 Chromium tests passed for the existing synthetic workflow after the evidence gate change. |
| `npm.cmd run build` | Passed; Next.js production build and backend source/wheel artifacts. |
| `node scripts/security-check.mjs` | Passed; 97 repository files checked after the final documentation update. |
| `npm.cmd run research:smoke -- --live` | First restricted-shell attempt unavailable; one approved read-only elevated attempt succeeded with two MCP tool calls. No paid model was called. |

Next task: persistent source freshness and policy before connecting live MCP results to opportunities, followed by human-reviewed six-pack evaluation data. PostgreSQL/Compose, fresh GitHub CI and private processing remain unverified. No model switch, billable resource, deployment or push occurred; token and billing telemetry were unavailable.

## Public guidance freshness — 2026-12-20

- Added `BC_LEARN_CACHE_TTL_SECONDS` (default 86400; allowed 0–604800) and an ignored `.local/learn-cache` record for the fixed public Learn topic. A cache record includes the canonical URL, checked excerpt/claim, retrieval time, expiry, and SHA-256 of the fetched page. Invalid, expired or corrupt records are not returned as evidence. A refresh compares the new page hash with the prior record and surfaces `source_changed`; it does not alter approvals or issued exports.
- `npm.cmd run research:smoke -- --live` succeeded after the cache change: source-validated official recovery guidance, two MCP tool calls, page hash `b9e90ac09bb9dc6ba242806dc7eb167bbe31d1f178849c1f3a45cdc6458837bc`. A subsequent backend process called `research(live=True)` and returned `source-validated True 0` (cached, zero MCP calls). The smoke command forces a refresh. Only public generic text was sent.
- Added tests for fresh reuse, expiry with network unavailable, corrupt/changed cache fields, fixture isolation, and changed page hash signaling. The opportunity pipeline still uses only recorded fixture evidence; live guidance cannot currently approve or change a finding. Wiring it requires dependency tracking, stale approval handling, and specialist applicability review.

Checks: `npm.cmd run test` **33 passed, 1 existing Starlette warning**; `npm.cmd run lint`, `npm.cmd run typecheck` (19 backend source files), `npm.cmd run build`, and `node scripts/security-check.mjs` (97 repository files) passed. The browser suite was not rerun for this cache-only change; its last result remains 3 passed in the preceding checkpoint. No model/provider charge, billable resource, deployment, commit or push was made.

## Public guidance review boundary — 2026-12-20

- Added a source-hash field to evidence, persisted public guidance candidates on the opportunity, and archived previous finding guidance when a reviewer accepts a replacement. `Service.stage_guidance` is a server-only method that checks the adapter result, canonical public URL, registered topic excerpt and claim, matching source hashes, and retrieval age. The normal opportunity analysis pipeline remains fixture-only; no API or worker action invokes the live adapter for an opportunity yet.
- Staging a new candidate archives only dependent clarification approvals, marks their questions and decisions stale, and keeps current finding guidance in place. The guidance review endpoint uses the existing tenant-scoped opportunity load and optimistic opportunity revision check. It requires a recorded applicability reason. Acceptance replaces current guidance; rejection retains it. Either outcome leaves dependent clarifications stale until edited and approved again. A pending candidate blocks reapproval. The API schemas and generated OpenAPI/browser types now expose this state.
- Integration tests use a constructed live-like result, not an MCP call. They verify targeted invalidation, duplicate-stage idempotency, tenant isolation, stale-revision refusal, approval blocking, acceptance/rejection, evidence history, and byte-for-byte preservation of an already issued client workbook. No semantic applicability metric or live opportunity research result is claimed.

### Checks for this change

| Command | Actual result |
|---|---|
| `npm.cmd run test` | 35 passed; one existing Starlette `httpx` deprecation warning. |
| `npm.cmd run lint` | Passed; Biome and Ruff clean after an import-order fix. |
| `npm.cmd run typecheck` | Passed; TypeScript and mypy clean in 20 backend source files. |
| `npm.cmd run contracts:generate`, `npm.cmd run contracts:check` | Passed; OpenAPI and browser types regenerated with guidance candidate/review contracts, then no drift. |
| `npm.cmd run rules:check` | Passed; four fixture rules and four hashes. |
| `npm.cmd run test:e2e` | 3 Chromium tests passed for the unchanged synthetic browser journey. |
| `node scripts/security-check.mjs` | Passed; checked 98 repository files for private paths and key patterns. |
| `npm.cmd run build` | Passed; Next.js optimized build and backend source/wheel artifacts. |
| `npm.cmd run security-check` | Incorrect command: npm has no such script. The standalone CI command above passed. |

Next guidance dependency: add an explicit bounded background refresh action that invokes the public Learn adapter and stages its checked result; test the full request-to-worker-to-review path while keeping fixture analysis as the default. The new review endpoint has no specialist role enforcement in synthetic sessions, so private use remains blocked. Docker/PostgreSQL and a fresh locked install remain unverified here. No private input, paid provider, billable resource, deployment, commit, push, or model switch occurred. Git still reports an unborn `main` with all source untracked; licensing remains an owner decision.

## Explicit public refresh job — 2026-12-20

- Added Alembic revision `0003` and job fields for a distinct guidance refresh kind, idempotency key, requested opportunity revision, finding, research status, candidate ID and counted search/fetch calls. `POST /api/v1/opportunities/{oid}/guidance/{finding_id}/refresh` requires a synthetic tenant session and current revision, permits only the registered recovery finding, rejects a second active refresh, and caps refresh requests at ten per opportunity. The workbench exposes this explicit action, job status, cancellation and an applicability reason with accept/reject actions. The most recent refresh job ID persists in the opportunity, so the page resumes polling after reload.
- The worker runs the existing fixed-topic Learn adapter only for a queued refresh job, outside a database transaction. The adapter has a 20-second timeout, bounded discovery and at most two search/fetch attempts. Before research, the worker checks that the session and request revision are current. After research, it checks the lease, tenant, session and revision again before staging a source-validated candidate. A cancelled or outdated job cannot stage its result. Partial/unavailable research completes with an explicit status and does not change evidence or approvals. Default analysis still uses recorded fixtures and makes no provider call.
- The API/worker/reviewer integration tests use constructed or mocked public research results; they do not call Microsoft Learn. Tests cover idempotent requests, tenant isolation, targeted stale approvals, immutable issued bytes, reviewer acceptance, unavailable research, queued and in-flight cancellation, stale revision refusal before network access, and rejection of a mismatched public source section. The source policy requires the exact registered Learn path and section. The browser suite confirms the new control is visible and continues to exercise the original fixture journey; it does not click through a live MCP refresh.
- Added `research:job-smoke`, an explicit live request-to-worker smoke using a temporary synthetic SQLite database. The first restricted-shell run completed as `unavailable` with zero search/fetch calls and staged no candidate. An approved read-only public-network retry succeeded; the root command then reproduced it: `source-validated`, two search/fetch calls, one candidate staged as `awaiting-review`. No reviewer accepted the live candidate. This verifies live request/worker/staging behavior for the fixed recovery topic, not semantic applicability, browser execution of the live path, or production availability.

### Checks for this change

| Command | Actual result |
|---|---|
| `npm.cmd run db:migrate` | Passed on the local default SQLite database, applying the current Alembic head. PostgreSQL migration was not exercised locally. |
| `npm.cmd run contracts:generate`, `npm.cmd run contracts:check` | Passed; OpenAPI and browser types include the refresh route and job state, with no generated drift. |
| `npm.cmd run lint` | Initially flagged formatting in two web files and one browser test; formatted them, then passed with Biome and Ruff clean. |
| `npm.cmd run typecheck` | Passed; TypeScript and mypy clean in 21 backend source files. |
| `npm.cmd run test` | Initially exposed an outdated test revision and an idempotent retry revision mismatch; both were fixed. Final result after the source-policy negative test: 40 passed, one existing Starlette `httpx` deprecation warning. |
| `npm.cmd run test:e2e` | 3 Chromium tests passed, including visibility of the public refresh control and existing keyboard/mobile/axe checks. No live refresh was triggered by the browser tests. |
| `npm.cmd run research:job-smoke` | Approved public-network run passed: worker completed, source-validated, two search/fetch calls, one candidate awaiting review. An earlier restricted-shell attempt was unavailable with zero calls. |
| `npm.cmd run rules:check` | Passed; four fixture rules and four fixture hashes. |
| `npm.cmd run build` | Passed; optimized Next.js build and backend source/wheel artifacts. |
| `node scripts/security-check.mjs` | Passed; checked 101 repository files for private paths and key patterns after adding the repeatable smoke script. |

Next independent task: build the six labeled synthetic development and held-out packs and obtain human review before any semantic metric claim. A fresh locked install and PostgreSQL/Compose path remain unverified; specialist role enforcement, private upload/authentication and a model provider remain outside the synthetic mode. No private data, paid provider, billable resource, deployment, commit, push or model switch occurred. Git remains an unborn `main` with all source untracked, and licensing remains an owner decision.

## Draft evaluation corpus and isolated install — 2026-12-20

- Added three development packs (Birch, Cedar, Quartz) and three held-out draft packs (Delta, Maple, Orchid) under `evals/datasets`. Each contains a short synthetic RFP, a companion document and line-anchored labels. CSV companions and explicit amendments exercise mixed-document and precedence review. The draft inventory has 30 proposed material gaps (15 held-out), 12 answer-closure cases, 30 owner candidates, six explicitly answered cases, six irrelevant checks, six deferred details and six proposed critical gaps across platform, networking, applications, data/AI and operations.
- Added `contracts/evaluation-pack.schema.json`, `evals/scorers/check_dataset.py`, a provisional normalized-LF SHA-256 manifest, a contamination record and a pending human-review sheet. `evals:check` validates schema, pack identity, source-line clause anchors, amendment references, case links, state/remaining-decision consistency, corpus counts and manifest drift. CI now runs this deterministic check. The manifest is a draft drift guard, not an independently frozen benchmark. The same coding agent authored and could inspect both splits. No labels or owner assignments have human agreement. No application predictions, semantic scores or manual baseline times exist; the current application only ingests Harbor.
- Staged root npm and backend manifests/source in a new ignored `.local` directory without altering the working dependency installations. Offline `npm ci` and `uv sync --locked` both passed, then the temporary copy was removed after checking its resolved absolute path. This verifies lockfile installation from available local caches on this workstation, not a remote fresh checkout or PostgreSQL behavior. No Docker, `psql`, `pg_ctl`, `postgres` command or local PostgreSQL service was found. The configured GitHub CI PostgreSQL job has not been observed because nothing was pushed.

### Checks for this change

| Command | Actual result |
|---|---|
| `services/backend/.venv/Scripts/python.exe evals/scorers/check_dataset.py --write-manifest` | Passed; wrote the provisional draft hashes and reported 6 packs, 15 development and 15 held-out gap labels, 12 closure cases, 30 owner candidates, 0 agreed owners and 0 reviewed packs. |
| `npm.cmd run evals:check` | Passed; additionally reported 6 answered, 6 irrelevant, 6 deferred and 6 proposed critical cases. `semantic_score` was `null`. |
| `npm.cmd run lint` | Initially failed on formatting in `scripts/run.mjs`; formatted that file. Final run passed with Biome and Ruff, including the new evaluation checker. |
| `npm.cmd run test` | 40 backend tests passed; one existing Starlette `httpx` deprecation warning. These remain Harbor fixture and integration-boundary tests, not six-pack semantic evaluation. |
| `node scripts/security-check.mjs` | Passed; checked 125 repository files for private paths and key patterns. |
| `npm.cmd ci --offline` in an isolated manifest copy | Passed; 67 npm packages installed from the local cache. Its audit line reported zero vulnerabilities, but no current online advisory result is claimed. |
| `uv.exe sync --project <isolated backend copy> --locked --offline` | Passed; built the copied package and installed 56 locked Python packages from the workspace uv cache. |
| `Get-Command docker,psql,pg_ctl,postgres`; `Get-Service '*postgres*'` | No matching executable or service found. PostgreSQL migration/concurrency tests remain unverified locally and in remote CI. |

Remaining gate: a knowledgeable independent reviewer must adjudicate each pack's material gaps, anchors, closure outcomes, criticality and owners, then record disagreements and any held-out contamination. Only then can a release reference set and meaningful denominators be established. PostgreSQL CI execution, licensing and private-processing decisions also remain open. No private upload, paid provider, billable resource, deployment, commit, push or model switch occurred.

## AI presales review and publication checks — 2026-12-22

- Reviewed all six synthetic RFP packs, companions and labels from presales, architecture, integration, data and operations perspectives. This was one AI assistant's review, not a Microsoft staff review or independent human sign-off. The detailed findings and public Microsoft Learn references are in `evals/ai-review-2026-12-21.md`. Microsoft Learn MCP supplied the public references on idempotent consumers, disaster recovery objectives, AI agent privilege and human oversight. No private bid data or paid model was sent.
- Corrected Birch's duplicate-processing question and conflicting answer, Cedar and Quartz recovery objective questions, Delta's device-to-gateway security scope, and Maple and Orchid's partially answered cases. Recorded held-out changes in `evals/contamination.json` and regenerated the provisional manifest. These corrections improve draft consistency but do not establish semantic accuracy. Criticality, owner agreements, anchor support and release labels remain for independent human review. No application predictions were made for these packs.
- The owner authorized a source commit and push to the existing GitHub origin on 2026-12-22. The checks below ran before staging. Publication outcome is recorded in Git history and the subsequent status entry.

| Command | Actual result |
|---|---|
| `npm.cmd run lint` | Passed; Biome checked 22 files and Ruff passed. |
| `npm.cmd run typecheck` | Passed; TypeScript and mypy checked 21 backend source files. |
| `npm.cmd run test` | 40 passed; one existing Starlette `httpx` deprecation warning. These are synthetic workflow tests, not semantic six-pack evaluation. |
| `npm.cmd run rules:check` | Passed; four fixture rules and four hashes. |
| `npm.cmd run evals:check` | Passed; six draft packs, 30 proposed gaps, 12 closure cases, zero agreed owners, zero human-reviewed packs, `semantic_score: null`. |
| `npm.cmd run contracts:check` | Passed; generated OpenAPI/browser type comparison had no drift. |
| `npm.cmd run build` | Passed; Next.js production build plus backend source and wheel artifacts. |
| `npm.cmd run test:e2e` | Three Chromium tests passed for the synthetic browser workflow. |
| `node scripts/security-check.mjs` | Passed; scanned 126 repository files for private paths and key patterns. This is a pattern scan, not a comprehensive secret audit. |

PostgreSQL behavior and remote CI remain unverified at this checkpoint. No deployment or hosted application was created, and no license was selected.

### Local commit and blocked publication — 2026-12-22

- `git add -A` initially could not create `.git/index.lock` under the workspace sandbox. An authorized elevated retry staged the 126 checked source files; `git diff --cached --check` found no whitespace errors. The staged list contained no ignored `.env`, local database, virtual environment, build output or browser artifacts. `.env.example` contains placeholders and empty provider fields.
- `git commit -m "Bootstrap BidClarity synthetic workbench and evaluation drafts"` succeeded as root commit `3fac44e` on `main` (126 files, 16,419 insertions).
- `git push -u origin main` failed with HTTP 403: GitHub reported permission denied to `myroad2cloud` for `upendra25312/BidClarity`. The connected GitHub integration confirmed the authenticated account `myroad2cloud` and repository permissions `pull: true`, `push: false`. It reports the public repository as empty (`size: 0`). No remote branch, GitHub Actions run or website deployment exists from this commit.
- Publication requires an authenticated GitHub account with write access to `upendra25312/BidClarity` or a grant of push access to the connected account. The repository URL is `https://github.com/upendra25312/BidClarity`; it does not currently show this local source. Do not claim the source is published until a successful push and remote verification.

### Publication unblocked and remote verified — 2026-12-22

- The owner completed GitHub device sign-in. `gh auth status` with keyring access showed `upendra25312` active with `repo` and `workflow` scopes. `gh auth setup-git` configured Git to use that account.
- `git push -u origin main` succeeded. `git ls-remote origin refs/heads/main` returned `061190bdbd9d7fef8a403ab78d2451d15d4a2cd9`; local `main` tracks `origin/main` with a clean working tree immediately after the push. The source is published at `https://github.com/upendra25312/BidClarity`.
- `gh run list --limit 5` showed the `Fixture verification` push workflow queued as run `51089079874` at the first check. Its outcome must be observed separately. This is source publication; no hosted frontend/backend or billable resource was deployed.

### Fresh GitHub CI build fix — 2026-12-22

- Published commit `40c8227` started workflow `51089282074`. Locked npm and uv installs, lint, typecheck, contracts, fixture rules, draft dataset check, backend tests, PostgreSQL migration/integration tests, npm audit and security check all passed. The backend build failed before browser tests: the fresh runner could not resolve `hatchling` from its empty cache because `scripts/run.mjs` forced `uv build --offline`.
- Removed the forced `--offline` argument from the root build command. The CI runner can fetch the build-system dependency from PyPI; callers can still opt into an offline build with `UV_OFFLINE=1` when its cache is populated. This does not call a paid provider or process private bid material.
- The unrestricted local `npm.cmd run build` could not reach PyPI from the sandbox and failed resolving `hatchling`. With `UV_OFFLINE=1`, the local build passed and produced source/wheel artifacts from the existing cache. `npm.cmd run lint` and `node scripts/security-check.mjs` passed after the change. The remote CI result for this fix remains to be observed.

- Commit `1a1aa13` published the build fix. `gh run watch 51090094409 --exit-status --interval 10` exited 0: fresh locked installs, lint, typecheck, contracts, rules, evaluation corpus check, backend tests, PostgreSQL migration/integration checks, npm audit, security check, production build and Chromium browser tests all passed. GitHub Actions emitted a nonblocking Node.js 20 deprecation annotation for actions/checkout@v4, actions/setup-node@v4 and astral-sh/setup-uv@v6. No hosted application was deployed; the GitHub URL is the source repository.

## GitHub Pages static preview — 2026-12-22

- The owner requested a GitHub Pages website. The delivery plan permits Pages as a static introduction; the app's Next.js dynamic routes, FastAPI and worker require a server. GitHub Pages was already configured for a workflow deployment at `https://upendra25312.github.io/BidClarity/` when checked with `gh api repos/upendra25312/BidClarity/pages`.
- Added `apps/web/pages-site` with a responsive introduction and interactive, fixed Harbor preview. It can select source-backed example findings, approve two questions for a browser revision, issue a sample CSV snapshot and show a stale approval after a fixed answer. No data is uploaded, persisted or sent to an API; no provider or private bid is used. The CSV is illustrative, while the full local app issues XLSX files through the backend. Added `.github/workflows/pages.yml` to check the static assets and deploy only that folder through GitHub Pages.
- `node --check apps/web/pages-site/demo.js` passed. `npx.cmd playwright test tests/e2e/pages-site.spec.ts` passed, checking issue, stale revision and unchanged downloaded CSV bytes. `npm.cmd run lint` initially found formatting in the new test; formatted it and reran successfully. `npm.cmd run typecheck` passed (21 backend source files). `npm.cmd run test:e2e` passed all four Chromium tests, including the new static preview test. `node scripts/security-check.mjs` passed on 132 repository files. A full-page local Chromium screenshot was inspected; the desktop layout rendered as intended. The workflow and public URL are not yet verified at this checkpoint.

- Commit `0d302d5` published the site and workflow. `gh run watch 51093181016 --exit-status --interval 10` passed: static check, artifact upload and Pages deployment succeeded. An elevated public GET of `https://upendra25312.github.io/BidClarity/` returned HTTP 200 with the expected title and preview content; `/BidClarity/demo.js` also returned HTTP 200. The browser web fetch tool could not access the URL, so the direct HTTP check and GitHub deployment run are the verification evidence.
- `gh run watch 51093180812 --exit-status --interval 15` passed the full app CI after publication, including locked installs, PostgreSQL tests, npm audit, production build and four Chromium tests. The nonblocking Node.js 20 deprecation annotation for third-party Actions remains. The website is a static, browser-only synthetic introduction; no hosted API, worker, private upload, live model analysis or semantic evaluation was deployed.

## Experimental local private intake — 2026-12-22

- The owner selected named accounts for multiple team members on separate computers, local laptop storage, no model calls, delete on demand, no application backup and an internal TLS certificate whose root each client can trust. These are design choices, not client processing authorization. No real client data was used.
- Added an opt-in `local_private` configuration that requires `BC_PRIVATE_PROCESSING_APPROVED`, a valid protected Fernet key and an isolated SQLite database. It mounts only private API routes; fixture routes and public Learn research are absent from this runtime. The default remains `local_fixture` and public GitHub Pages contains synthetic content only.
- Added local account provisioning/password reset/removal with hidden password prompts, salted scrypt hashes, expiring hashed bearer sessions and failed-login throttling. Project owners invite existing users; membership gates document access and owners control deletion. Originals, extracted text, project aliases and document names are encrypted in the private database; metadata-only audit events record actions.
- Added bounded PDF, DOCX and XLSX extraction with page, paragraph or sheet anchors. Files are limited to 8 MB, ZIP archive members and expansion are bounded, scanned PDFs are partial, and spreadsheet formula cells are skipped and flagged. Added a private Next page for login, projects, members, upload, extracted text, original download and delete. Generated the HTTP contract and browser types. Added a prepared HTTPS LAN Compose/Caddy stack and operator guide in `docs/private-mode.md`.
- Deletion removes records from the application database and denies later API access; it is not forensic erasure from SQLite remnants, filesystem snapshots or OS backup. The application creates no automatic backup. The private intake does not analyze bid gaps, call any model, run clarification approvals or issue exports. It is not a complete private bid workflow or pilot-ready.

| Command or check | Actual result |
|---|---|
| `uv.exe add --project services/backend 'pypdf>=7.3,<8' 'python-docx>=1.2,<2' 'cryptography>=45,<52'` | Resolved dependencies into `services/backend/uv.lock`; no provider API call. |
| `npm.cmd run contracts:generate`; `npm.cmd run contracts:check` | Passed; regenerated OpenAPI and browser types and found no drift. |
| `npm.cmd run lint`; `npm.cmd run typecheck` | Passed; mypy checked 25 backend source files. Final lint repeat passed on 26 web/script files and Ruff. |
| `npm.cmd run test` | Passed twice; final run 43 backend tests, one existing Starlette/httpx deprecation warning. New tests use synthetic files and assert account scope, encrypted storage, deletion, mode gate and partial extraction. |
| `npm.cmd run test:e2e` | Five Chromium tests passed; the new private UI browser test uses a mocked API. It does not prove the live frontend-to-backend path. |
| `npm.cmd run rules:check`; `npm.cmd run evals:check` | Passed; evaluation corpus remains six agent-draft packs, zero human-reviewed, `semantic_score: null`. |
| `UV_OFFLINE=1` with `npm.cmd run build` | Passed; Next production build and backend source/wheel artifacts. |
| `npm.cmd run db:migrate` with an ephemeral synthetic private key; `npm.cmd run dev:private`; `npm.cmd run private:health`; local GET `/private` | Migration passed; local API returned `{"mode":"local_private","model_calls":false}` and the private page returned HTTP 200. The local servers were stopped after the check. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 144 repository files, and diff had no whitespace errors. The pattern scan is not a full security audit. |
| `Get-Command docker,caddy` | Neither executable was available locally. HTTPS Compose, certificate trust and multi-device behavior remain unverified. |

Before real client use: obtain and record processing permission and approved host/users/retention; choose the actual LAN DNS name and IP; install and validate the internal CA root on each team computer; verify firewall and backups; isolate document parsing with hard time/memory limits; review key recovery/rotation and deletion policy; run a team-device pilot; then build and evaluate the private finding, revision approval and immutable export workflow. No private deployment, billable resource or paid provider was created in this milestone.

## Laptop folder to clarification workflow — 2026-12-22

- The owner clarified the end-user goal: a presales user should select or drop a customer migration-project folder on their own laptop, keep customer files there, and prepare questions for the client from those files. The owner previously chose no model calls. The default synthetic demo and public Pages preview remain separate; this workflow runs only in gated `local_private` mode on the host laptop.
- Added browser folder selection and drag/drop with a review list, sequential import, supported-file filtering, a 100-file/128 MB per-batch limit and visible partial-import status. The backend accepts validated relative document paths (up to eight segments), encrypts those paths with each original/extraction, and rejects traversal. The browser never reads an arbitrary server filesystem path; it sends only files the user selected to the local private API. The original source folder remains untouched. Individual files still have the existing 8 MB/parser limits.
- Added human-authored client clarification drafts linked to an exact extracted excerpt and recorded bid impact. A project owner approves the exact question revision; editing returns it to draft. Adding another document stales approved questions conservatively. The owner previews client rows and issue requires that exact preview digest. Owner issue creates an encrypted XLSX snapshot with approved questions, document filenames and blank response fields only; folder paths, excerpts and internal impact are excluded. Existing issued bytes remain unchanged after a later question edit. Explicit document deletion removes its linked questions and all stored issues for that project because an issue may contain derived content; downloaded copies cannot be recalled. Project deletion removes all project records. No automatic question generation, semantic gap validation, amendment reconciliation or client answer workflow exists in private mode.
- Fixed the relative private-key path so the documented `.local/private.key` is resolved from the repository root even when backend commands run from `services/backend`. Updated the README, private operator guide, task list, handoff and repository map. No real client material or external model/provider call was used.

| Command | Actual result |
|---|---|
| `npm.cmd run contracts:generate`; `npm.cmd run contracts:check` | Passed; OpenAPI and generated browser types include private questions and issues, with no final drift. |
| `npm.cmd run lint`; `npm.cmd run typecheck` | Passed after formatting/import fixes; mypy checked 26 backend source files. |
| `npm.cmd run test` | 46 backend tests passed; one existing Starlette/httpx deprecation warning. Synthetic tests cover folder path rejection, exact-source question, member/owner scope, approval revision, immutable workbook bytes, deletion and formula-safe cells. |
| `npm.cmd run test:e2e` | Five Chromium tests passed. The private UI test selects a synthetic folder and uses a mocked API for question/issue actions; it is not a live LAN or real-client test. |
| `npm.cmd run db:migrate` with ephemeral in-process key and `BC_MODE=local_private` | Passed through Alembic revision `0005` on an ignored synthetic local database. No actual client account or file was created. |
| `npm.cmd run rules:check`; `npm.cmd run evals:check` | Passed; six draft packs still have zero human reviews and `semantic_score: null`. |
| `UV_OFFLINE=1` plus `npm.cmd run build` | Passed; Next production build including `/private`, and backend source/wheel. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 149 repository files and diff had no whitespace errors. These are not a comprehensive security audit. |

Pilot blockers: explicit client processing permission and approved retention/device policy; parser process time/memory isolation and malicious-document review; full disk/key protection and deletion/backup review; actual LAN DNS/IP/internal CA trust and multi-device tests if sharing is required. Docker/Caddy remain unavailable locally. The local-only human-written clarification path is implemented and synthetic-tested, but no automated semantic quality, live private deployment or production assurance is claimed.

- Source commit `5585aac` was pushed to `origin/main` and remote `refs/heads/main` matched `5585aac8f68a6b31aacf7fe748d923addbcf2c29`. `gh run watch 51110119984 --exit-status --interval 10` exited 0: locked installs, lint, typecheck, contracts, rules, eval checks, 46 backend tests, PostgreSQL migration/integration checks, npm audit, security scan, build and five Chromium browser tests all passed. A nonblocking Node.js 20 deprecation annotation for third-party Actions remained. This verifies source CI, not a private LAN deployment or semantic accuracy.

## Private parser process boundary — 2026-12-23

- Moved PDF/DOCX/XLSX extraction out of the authenticated API process into a short-lived local Python subprocess. The parent sends only the document name and bytes over stdin; the child receives a filtered environment without `BC_` settings or provider credentials. It writes bounded structured output to stdout. The parent applies a ten-second wall timeout, kills a timed-out child, validates output and stores nothing when extraction fails. Unix children apply an eight-second CPU limit and a 512 MB address-space limit. Windows children do not yet have a validated hard memory limit, so this is a partial parser-hardening milestone rather than a real-client pilot clearance.
- Limited extraction warnings to 200 plus an omission notice, preventing a formula-heavy spreadsheet from producing an unbounded warning list. Added a synthetic timeout test that checks child termination, credential filtering and no stored document. No actual client data, model, research call or LAN deployment was used.

| Command | Actual result |
|---|---|
| `npm.cmd run lint` | Passed after formatting. |
| `npm.cmd run typecheck` | Passed; mypy checked 27 backend source files. |
| `npm.cmd run test` | 47 backend tests passed; one existing Starlette/httpx deprecation warning. These tests ran on Windows with synthetic documents. |
| `UV_OFFLINE=1` with `npm.cmd run build` | Passed; the backend source/wheel includes the parser child module and Next production build completed. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 150 repository files and the diff had no whitespace errors. This is not a comprehensive security audit. |

Next proof: verify the subprocess path in Linux CI, validate hard memory containment on Windows, and complete the device/key/backup/security and client-permission gates before handling real files. The parser subprocess is a resource boundary, not a guarantee that malicious documents are harmless.

- Commit `cea917e` reached GitHub, but CI run `51260457555` failed at `npm run typecheck` before tests: Linux mypy reported that `subprocess.CREATE_NO_WINDOW` does not exist on that platform. Changed the Windows-only process flag lookup to `getattr(subprocess, "CREATE_NO_WINDOW", 0)` and made the root `typecheck` run mypy for both Linux and Windows. Local `npm.cmd run lint`, dual-platform `npm.cmd run typecheck`, `npm.cmd run test` (47 passed) and an explicit `.venv/Scripts/python.exe -m mypy --platform linux src/bidclarity` then passed. The first Linux run is a recorded failure; the corrected commit still needs remote verification.

- Correction commit `d5af408` was published. `gh run watch 51261041625 --exit-status --interval 10` exited 0: fresh locked installs, dual-platform typecheck, 47 backend tests, PostgreSQL migration/integration checks, audit, security scan, build and five Chromium browser tests all passed on GitHub's Linux runner. This verifies the Unix parser path with synthetic tests. Windows hard parser memory containment, real client approval and a LAN/device pilot remain unverified.

## Windows parser limit and laptop setup — 2026-12-23

- Added a Windows Job Object in the private parser child with a 512 MB committed-memory process cap and kill-on-close. The child installs the limit before importing PDF/DOCX/XLSX libraries or reading document bytes. If the Win32 API setup fails, the child exits and the parent rejects the upload. A Windows-only synthetic test applied a 128 MB cap to a child and verified that a 256 MB allocation did not succeed. This establishes the tested memory boundary on this Windows workstation; it does not establish safety against every hostile document.
- Added `npm run private:setup -- <username>` for an approved, empty laptop state. It defaults to a loopback hostname, generates the ignored local key, applies migrations, and asks for the first password at a hidden prompt. It refuses operation without the processing attestation, refuses a direct environment key, and refuses to replace a missing key when a private database already exists. The existing ignored `.local/bidclarity-private.db` on this workstation has no `.local/private.key`, so no positive setup was run against it and no existing data was removed.
- Read the Microsoft Learn Win32 Job Object documentation for the extended limit structure and process assignment. Its documented process-memory flag caps committed memory after job association; prior allocations are not checked. The child associates before loading document parsers or reading the document. This is a resource limit, not semantic validation or a full malware sandbox.

| Command or check | Actual result |
|---|---|
| `npm.cmd run lint` | Passed; Biome checked 29 files and Ruff passed. |
| `npm.cmd run typecheck` | Passed; mypy reported no issues in 29 backend source files for both Linux and Windows targets. |
| `npm.cmd run contracts:check` | Passed; generated OpenAPI and browser types had no drift. |
| `npm.cmd run test` | 48 backend tests passed on Windows, including the synthetic Job Object exhaustion test; one existing Starlette/httpx deprecation warning. |
| `UV_OFFLINE=1` with `npm.cmd run build` | Passed; Next production build and backend source/wheel artifacts. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 152 repository files and the diff had no whitespace errors. This is not a comprehensive secret or security audit. |
| `BC_PRIVATE_PROCESSING_APPROVED=false` with `npm.cmd run private:setup -- syntheticuser` | Refused as designed (exit 1); no key or user created. |
| `BC_PRIVATE_PROCESSING_APPROVED=true` with `BC_PRIVATE_ENCRYPTION_KEY_FILE=.local/private.key` and `npm.cmd run private:setup -- syntheticuser` | Refused as designed (exit 1) because the ignored private database exists but the key is missing; no key was created. |

Open work: run positive setup on an isolated fresh laptop state and a live synthetic folder-to-question-to-workbook frontend/backend smoke; review OS backups, key recovery and deletion with the operator/client; obtain actual client processing permission before real documents; validate HTTPS and separate accounts on actual team devices if LAN sharing is needed. Docker/Caddy are unavailable here. No client file, model call, private deployment or billable resource was used.

- Source commit `5ac1e8e` was pushed to `origin/main`. `gh run watch 51269047389 --exit-status --interval 10` exited 0: fresh locked installs, dual-platform typecheck, contracts, rules, evaluation inventory, backend tests, PostgreSQL migration/integration, audit, security check, build and five browser tests all passed on the Linux runner. The Windows-only memory exhaustion test was exercised locally, not by Linux CI. A nonblocking Node.js 20 deprecation annotation remains for third-party Actions. This verifies source checks, not private-data pilot readiness.

## Isolated laptop workflow smoke — 2026-12-23

- Created a disposable checkout under ignored `.local/smoke-checkout-20261223`, with copied application source and links to already-installed dependencies. Set `PYTHONPATH` to that copy so its private key and SQLite database resolved inside the disposable checkout. The pre-existing ignored root `.local/bidclarity-private.db` was not moved or deleted; its missing root key remained missing after the check. Only synthetic documents and an account named `smokearchitect` were used.
- `npm.cmd run private:setup -- smokearchitect` generated the disposable key and applied migrations. The first attempt waited at `getpass` because piped input did not reach the hidden prompt; that disposable Python child was stopped. The interactive retry completed first-account creation with a synthetic password. Both the isolated key and database existed afterward. No account or key was created in the root private state.
- Added an opt-in Playwright test in `tests/e2e/private-live.spec.ts`. It requires a synthetic folder, synthetic password and `BC_SYNTHETIC_SMOKE_ISOLATED=true`, and uses no mocked private API routes. Against the disposable `npm.cmd run dev:private` service at loopback, it checked private health (`model_calls: false`), signed in, created a synthetic project, imported a generated DOCX folder, opened the extracted text, saved an exact-source human-written question, approved and previewed it, issued a workbook and downloaded XLSX bytes. Both first and final opt-in runs passed. The test checks the downloaded ZIP/XLSX signature and size; the backend integration test separately inspects safe workbook cells. The service ports were stopped afterward.
- Reviewed key, backup and deletion code. The app creates no automatic backup, and `.local/` is ignored by Git. Key creation requests owner-only file mode, but does not inspect or tighten inherited Windows ACLs. Database document/original/question/workbook contents are encrypted; deleting a document/project removes application rows and linked stored issues while metadata-only audit events remain. SQLite/WAL remnants, downloaded workbooks, the original source folder, OS backups and snapshots are beyond application deletion. There is no key rotation or built-in recovery. Operator/client review of disk encryption, ACLs, backups, retention and downloaded copies remains required.
- Stopped the disposable loopback services and verified ports 3000/8000 were no longer listening. Removed the two dependency junctions, verified the original dependencies remained, then removed only the disposable checkout after confirming it was inside workspace `.local/` and contained no other reparse points. The root ignored private database and its missing key were left unchanged.

| Command or check | Actual result |
|---|---|
| `npm.cmd run private:setup -- smokearchitect` in the disposable checkout with synthetic private-mode variables | Passed on the interactive retry; first piped-input attempt stalled at the hidden password prompt and was stopped. |
| `npm.cmd run dev:private`; `Invoke-RestMethod http://127.0.0.1:3000/api/v1/private/health` | Disposable loopback service started; health returned `local_private` and `model_calls: false`. |
| `npx.cmd playwright test tests/e2e/private-live.spec.ts` with the three explicit synthetic smoke variables | 1 real frontend/backend Chromium test passed; no private API mock. |
| `npm.cmd run lint` | Initially failed on new test formatting and non-null assertions; fixed both. Final run passed on 30 checked files plus Ruff. |
| `npm.cmd run typecheck`; `npm.cmd run contracts:check` | Passed; mypy checked 29 source files for both target platforms and generated contracts had no drift. |
| `npm.cmd run test` | 48 backend tests passed; one existing Starlette/httpx deprecation warning. |
| `npm.cmd run test:e2e` without private smoke variables | 5 fixture/mock browser tests passed, 1 opt-in private-live test skipped. The default run does not upload to private mode. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 153 repository files and diff had no whitespace errors. |

This synthetic smoke proves the local UI/API mechanics for the tested path. It does not prove semantic question quality, hostile-document safety, client permission, deletion from backups, Windows file ACL suitability or LAN HTTPS behavior. No real client file, model call, provider call or deployment was involved.

- Source commit `b65852d` was pushed to `origin/main`. `gh run watch 51304983623 --exit-status --interval 10` exited 0: fresh locked installs, lint, dual-platform typecheck, contracts, rule and evaluation checks, backend tests, PostgreSQL checks, audit, security check, build and browser tests all passed on GitHub's Linux runner. The routine browser run keeps the new private-live test skipped without its explicit synthetic variables; the real private test was run separately on the Windows loopback checkout. The third-party Actions Node.js 20 deprecation annotation was nonblocking.

## Native Windows private-key ACL gate — 2026-12-23

- Consulted [Microsoft Learn's file-security documentation](https://learn.microsoft.com/windows/win32/fileio/file-security-and-access-rights) and [Set-Acl guidance](https://learn.microsoft.com/powershell/module/microsoft.powershell.security/set-acl). New Windows files inherit their parent directory's ACL by default. The ignored `.local` directory on this workstation grants several broad inherited principals access, so file-mode `chmod` alone did not establish the intended key boundary.
- Added a Windows-only key-file ACL helper. `generate-key` creates an empty file, removes inherited access, grants only the current account, SYSTEM and Administrators, verifies the resulting DACL, and only then writes the Fernet key bytes. Failure removes the newly created empty file. Native private startup checks ownership, protected DACL, allowed principals, current-account read access and a regular non-reparse file before reading the key. The check uses a static PowerShell script with only the key path in a filtered environment; it does not send key bytes or `BC_` secrets to the subprocess. Direct environment keys are now rejected in `local_private` mode, including when a key file is absent.
- An empty disposable `.local` file with inherited permissions was rejected. After restriction it passed, and adding an Everyone-read ACE made it fail again. The disposable file was removed. A Windows integration test exercises key creation, startup acceptance, inherited rejection and an Everyone-read rejection using only synthetic keys. Existing private integration tests now use protected temporary key files.

| Command or check | Actual result |
|---|---|
| Direct `pytest` without a workspace `--basetemp` | Failed before test setup because the sandbox denied access to `C:\Users\user\AppData\Local\Temp\pytest-of-user`; no application assertion failed. Retried with a workspace `.local` basetemp. |
| `services/backend/.venv/Scripts/python.exe -m pytest services/backend/tests/integration/test_private_intake.py -q --tb=short --basetemp=E:\BidClarity\.local\pytest-acl` | 9 private integration tests passed on Windows; one existing Starlette/httpx warning. |
| Targeted Windows ACL test with a separate workspace basetemp | 1 passed after adding the inherited-ACL negative case. |
| `npm.cmd run lint`; `npm.cmd run typecheck` | Passed; Ruff/Biome clean and mypy found no issues in 30 backend source files for Linux and Windows targets. |
| `npm.cmd run test` | 49 backend tests passed on Windows; one existing Starlette/httpx warning. |
| `npm.cmd run contracts:check`; `UV_OFFLINE=1` with `npm.cmd run build` | Passed; no HTTP contract drift, Next build and backend source/wheel built. |
| `npm.cmd run test:e2e` | 5 routine browser tests passed and 1 opt-in private-live test skipped. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 154 repository files and diff had no whitespace errors. |

This is a conservative native Windows key-file check, not a full device security review. It does not validate the `.local` directory or database ACL, stop administrators or backup privileges, guarantee secure deletion, or inspect Windows host ACLs from a Linux Docker container. Existing permissive keys are refused rather than silently changed. Client processing approval, device backup/retention policy and a LAN test remain open. No client data, model call, billable resource or deployment was used. The current capable development model was retained; token and cost telemetry were not available.

- Source commit `edcea1c` was pushed to `origin/main`. `gh run watch 51331791907 --exit-status --interval 10` exited 0: fresh locked installs, lint, dual-platform typecheck, contracts, rules, evaluation inventory, backend tests, PostgreSQL checks, audit, security check, build and routine browser tests all passed on the Linux runner. The Windows ACL test was exercised locally and skipped on Linux; the opt-in live private browser test was skipped in routine CI. A nonblocking third-party Actions Node.js 20 deprecation annotation remained.

## Native private-state directory and LAN host preflight — 2026-12-23

- Reviewed [Microsoft Learn ACE inheritance rules](https://learn.microsoft.com/windows/win32/secauthz/ace-inheritance-rules) and [file security](https://learn.microsoft.com/windows/win32/fileio/file-security-and-access-rights), plus [SQLite WAL file behavior](https://www.sqlite.org/wal.html). A directory needs restricted inheritable ACEs for newly created database, WAL and shared-memory files. The existing workspace `.local` directory has broad inherited permissions and contains ignored files, including an old synthetic private database without its key; it was not changed or deleted.
- Native Windows `generate-key` now prepares an empty `.local` directory with a protected ACL limited to the current account, SYSTEM and Administrators before creating the key. An existing nonempty directory with an unsafe ACL is refused without changing its contents. Private database connection setup checks the directory and any existing `bidclarity-private.db`, `-wal` and `-shm` files for unexpected allowed principals or reparse points. New SQLite sidecars inherit from the protected directory; their behavior was exercised with synthetic files, not a live customer database.
- Added `npm run private:lan-preflight` for a Windows Docker host. It checks the host `.local` directory and key, prepares an empty `.local/private-data` directory, and rejects broad ACLs on existing host database sidecars. The documented operator sequence runs it before Compose. Running the command in this existing checkout refused its broad `.local` ACL (exit 1) without changing the ignored files. A disposable Windows test passed the positive host preflight and rejected an Everyone-readable synthetic host database. Docker/Caddy were unavailable, so the actual LAN stack remains unverified. Direct `docker compose` invocation can bypass this operator preflight.

| Command or check | Actual result |
|---|---|
| Targeted disposable Windows directory/database/host preflight test with workspace `--basetemp` | 1 passed; included existing-content refusal, protected empty directory, inherited SQLite and WAL files, and broad database refusal. |
| `npm.cmd run private:lan-preflight` in the current checkout | Refused as designed (exit 1) because the real `.local` ACL is broad; no existing local data was modified. |
| `npm.cmd run lint`; `npm.cmd run typecheck`; `npm.cmd run contracts:check` | Passed; Ruff/Biome, both mypy platform targets (30 source files) and generated HTTP contracts. |
| `npm.cmd run test` | 50 backend tests passed on Windows; one existing Starlette/httpx warning. |
| `UV_OFFLINE=1` with `npm.cmd run build` | Passed; Next production build and backend source/wheel artifacts. |
| `npm.cmd run test:e2e` | 5 routine Chromium tests passed, 1 opt-in private-live test skipped. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 154 repository files and diff had no whitespace errors. |

The application does not rewrite ACLs around existing files, validate native Linux host permissions, guarantee secure deletion or prevent OS backup privileges. The Windows host preflight is an operator step, not enforcement inside Docker. Real client processing permission, approved backup/key/retention policy and an actual team-device HTTPS pilot are still required. No client data, model call, billable resource or deployment was used. The current capable development model was retained; usage telemetry was unavailable.

- Source commit `02b33a0` was pushed to `origin/main`. [GitHub Actions run `51339439594`](https://github.com/upendra25312/BidClarity/actions/runs/51339439594) completed successfully on the Linux runner, including the routine fixture checks and browser suite. The Windows ACL negative cases were verified locally; the Linux runner skips the Windows-only test. GitHub CLI's stored login was invalid, but Git's credential permitted the push and the connected GitHub read tool verified the run. No private data was published.

## LAN configuration readiness — 2026-12-23

- The current Windows workstation has no `docker` or `caddy` command, no Docker installation in the standard program directory, and no installed WSL distribution. Its ignored `.local` directory still fails the Windows host ACL preflight as designed. Therefore no container, internal certificate, LAN listener or second-device login was started or tested here.
- The private-mode guide now includes the missing one-time host key creation step before `private:lan-preflight`. It distinguishes that key from the first account created inside the Docker database. Existing keys and ignored local files are preserved; the documented operator must review unsafe existing ACLs rather than replacing them.
- Added a CI `docker compose -f compose.private.yml config --quiet` check with synthetic environment values. This parses/interpolates the private Compose configuration without building or starting containers. It does not validate Caddy runtime behavior, actual TLS trust, Windows bind mounts or team-device access.
- `npm.cmd run lint` passed (Biome 30 files and Ruff); `node scripts/security-check.mjs` passed (154 repository files); `git diff --check` passed. The Compose command cannot run locally because Docker is absent.
- Source commit `3d01062` was pushed to `origin/main`. [GitHub Actions run `51341470184`](https://github.com/upendra25312/BidClarity/actions/runs/51341470184) passed, including the new Compose configuration parsing step and the full routine fixture workflow. This proves the YAML can be interpolated by Compose on the Linux runner; it does not start Caddy or test Windows bind mounts, certificate trust or two devices.
- Added a synthetic two-account LAN acceptance procedure to `docs/private-mode.md`: verified certificate, HTTPS health from a second device, access denial before invitation, access after invitation, owner-only deletion and cleanup. It has not been run because the current laptop lacks Docker/Caddy and a second test device is not available in this workspace.

## Six open-task checkpoint — 2026-12-23

The owner asked for the next six unchecked tracker entries and delegated a license choice and an expert-perspective review. The current capable development model was retained; model/effort and usage telemetry were unavailable. No parallel agents were used.

1. **LAN runtime:** Docker/Caddy and WSL remain absent on this Windows laptop. The owner chose this laptop for the two-device synthetic test after Docker is installed. The documented LAN test remains unrun, including real certificate trust and account separation over the network. `npm.cmd run private:lan-preflight` refused the current ignored `.local` directory because of its broad ACL (exit 1); no ignored state was changed.
2. **Device policy:** Added `docs/private-pilot-readiness.md` with the exact operator/client decisions needed for backup and sync, key recovery or accepted loss, retention, downloaded copies, Windows access and LAN trust. It records the existing choices but no new policy approval. The worksheet contains no client identifiers or secrets.
3. **Client processing permission:** Still absent; the `BC_PRIVATE_PROCESSING_APPROVED` flag remains an operator attestation, not evidence of permission. No real client files were opened or uploaded.
4. **Six synthetic packs:** `npm.cmd run evals:check` passed. It reported 6 packs, 30 draft material gaps (15 held out), 12 answer-closure cases, 30 owner candidates, 0 agreed owners, 0 human-reviewed packs and `semantic_score: null`. The reference set is not frozen.
5. **Independent review:** The implementing assistant inspected all 30 proposed gap source lines and 12 answer records from presales, architecture, security, data and operations perspectives. `evals/review-status.md` now identifies four cases requiring independent judgment (`QUARTZ-A2`, `DELTA-G4`, `MAPLE-G1`, `ORCHID-G2`). No second human or Microsoft staff reviewer participated; no label or held-out record was changed, and no semantic metric was claimed.
6. **License:** After the owner delegated selection, chose MIT for repository source because its short permissive terms support local and commercial use with preservation of the copyright/license notice. Added the standard root `LICENSE`, package metadata and README/CONTRIBUTING updates. The attribution uses the repository's commit author, Upendra Kumar. Dependencies retain their own licenses; this change does not assert rights over third-party code. The choice follows [OSI's MIT license text](https://opensource.org/license/mit) and [GitHub's repository licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).

| Command or check | Actual result |
|---|---|
| Targeted synthetic private membership/encryption/deletion integration test with workspace `--basetemp` | 1 passed; one existing Starlette/httpx deprecation warning. |
| `npm.cmd run private:lan-preflight` | Refused the broad existing `.local` ACL as designed (exit 1); no state migration or Docker run. |
| `npm.cmd ci --dry-run --offline --ignore-scripts` | Passed after synchronizing package metadata into `package-lock.json`; did not install or run scripts. |
| `uv lock --project services/backend --offline` | First attempt failed on inaccessible default user cache; retry with `UV_CACHE_DIR=E:\BidClarity\.cache\uv` passed, with no lockfile change. |
| `uv sync --project services/backend --locked --offline` with workspace cache | Passed; rebuilt the local backend package after the metadata change. |
| `npm.cmd run lint`; `npm.cmd run typecheck`; `npm.cmd run evals:check` | Passed; both mypy platform targets checked 30 source files. Evaluation inventory remained unreviewed as above. |
| `UV_OFFLINE=1` with `npm.cmd run build`; `node scripts/security-check.mjs`; `git diff --check` | Passed; Next and backend source/wheel built, pattern scan checked 156 repository files, and no whitespace errors. Next regenerated `apps/web/next-env.d.ts`; its tracked development references were restored because the generated change was unrelated. |

The missing inputs are a Docker-equipped host plus second device, actual operator/client device policy and processing approval, and an independent human reviewer for the labels. Until then, private use remains synthetic-only and the evaluation has no semantic quality score. No provider/model call, billable resource or deployment was made.

- Source commit `4471d1c` reached `origin/main`. [GitHub Actions run `51353915972`](https://github.com/upendra25312/BidClarity/actions/runs/51353915972) completed successfully, including locked installs, the private Compose configuration parse, backend/PostgreSQL checks, package build and routine browser tests. GitHub's repository metadata identified the new root license as `MIT`. This run used synthetic/fixture data; it did not test Docker LAN runtime, client processing or semantic quality.

## Manual Claude assistance choice and synthetic pack — 2026-12-23

- The owner changed the processing preference: relevant client-file excerpts may be sent to Claude's model service, with manual Claude Code assistance first and a possible in-app API/provider path later. This supersedes the earlier owner preference for no model calls, but the current application still makes none. A subscription does not provide an in-app API credential under [Anthropic's integration terms](https://code.claude.com/docs/en/legal-and-compliance). The owner said client approval exists, then asked for sample data instead of providing its scope. No actual client authorization details were verified; the real-data gate remains closed.
- Added an invented London migration request, network annexure and limited amendment under `fixtures/synthetic/claude-manual-migration/`. The adjacent `approval-example.json` explicitly says it is synthetic and invalid for real client data. `docs/claude-manual-review.md` provides a bounded manual prompt requiring exact source excerpts, full-pack answer search, suppression of already answered questions and human review before entry into BidClarity. The Markdown fixture was not imported through the private PDF/DOCX/XLSX uploader, and no Claude model output was evaluated.
- The Claude Code CLI shim is installed (`claude.cmd --version` reported `2.1.263`). Plain `claude --version` hit this workstation's PowerShell script-execution block; `claude.cmd --version` worked. No authentication method or subscription entitlement was inspected, and no Claude session, API request, model call or billable provider was started.

| Command or check | Actual result |
|---|---|
| Python read of the three new Markdown files and JSON parse of `approval-example.json` | Passed; asserted `synthetic_example: true`, `valid_for_real_client_data: false` and a `NOT-APPROVAL` reference. |
| `node scripts/security-check.mjs`; `git diff --check` | Passed; pattern scan checked 161 repository files and diff had no whitespace errors. |

Next dependency: verify the real client's approved Claude service/account, permitted content, users, purpose, retention/region and expiry outside this public repository. Then a user can manually exercise the approved scope. The in-app path needs separately configured provider/API credentials, bounded transfer and an evaluation with synthetic documents before any real use. The current code and fixture mode were not changed.
