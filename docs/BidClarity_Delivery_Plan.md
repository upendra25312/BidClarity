# BidClarity: audited delivery plan

Version: 1.3 | Prepared: 19 December 2026 | Updated for a new GitHub repository

Status: audited implementation specification and proposed acceptance targets. Document audit completed; software validation remains pending. No repository has been inspected or application implemented as part of creating this plan. Tool integrations and service support must be verified during implementation.

## 1. Product promise and boundaries

Help Azure pre-sales teams identify and resolve unanswered decisions before committing scope and effort. Private users consume an authenticated browser application; the public synthetic demo uses isolated, short-lived sessions. Codex builds and maintains it. A public demonstration uses synthetic documents. GitHub hosts source, tests and project evidence. GitHub Pages is optional for a static introduction, not the processing backend.

Support classification across the Azure portfolio: platform/governance, compute, application modernization, containers, networking/hybrid, storage, databases, data/analytics, AI/agents, identity/security, integration/APIs, operations, resilience, FinOps, migration and specialized workloads. Include Microsoft Fabric as an adjacent Microsoft platform where applicable; do not mislabel it as an Azure resource service.

Coverage has three independent dimensions: document classification, researched guidance, and evaluated review rules. Display each honestly. A service name match is not proof of review competence.

Initial validation target: platform/networking and AI/data, with cross-domain dependencies and operational ownership. This does not exclude other domains. They remain research-assisted or uncovered until tested. Extend through rule packs rather than separate applications.

Exclude automatic client submission, autonomous Azure deployment, invented staffing or pricing, bid/no-bid decisions, proposal decks and resource-loading generation from the first release. Those are later capabilities, not concealed unfinished requirements.

## 2. Incorporation of the audit

| Audit issue | Design response | Acceptance evidence |
|---|---|---|
| Undefined missing information | Classify decision stage: bid, discovery, design, delivery | Design-stage detail is deferred unless it changes the bid |
| Guidance treated as obligation | Separate client obligation, Microsoft guidance, internal policy and hypothesis | Recommendation cannot become mandatory without an explicit source |
| Weak traceability | Exact excerpt, location, version/hash and typed evidence relationship | Reviewer can navigate to supporting original content |
| Document conflicts | Authority and precedence records, explicit supersession and conflict review | An amendment overrides only its affected clauses |
| Unknown quality | Human-reviewed reference set and manual baseline | Counts, denominators, misses and unnecessary questions published |
| Broad unproven support | Coverage matrix with rule versions and evaluation status | Unsupported areas remain visible |
| Excess agents | Controlled stages with structured outputs | Each stage validates, persists and resumes |
| Full rerun after updates | Dependency graph and targeted invalidation | Unrelated approved items remain unchanged |
| Incomplete security | Opportunity authorization, constrained tools, data boundaries | Negative access and injection tests pass |
| Weak reviewer choices | Ask, assume, defer, dismiss, internal decision | Each choice records reason, actor and version |

## 3. User journeys and UX

Roles: lead architect, domain specialist, bid manager and pre-sales leader. Use real authorization for private deployments; role labels alone are not access control.

1. Create opportunity: client alias, bid stage, clarification deadline/time zone, scope, delivery model, teams, constraints and permitted processing policy.
2. In local development or an approved private deployment, upload bid packs: PDF, DOCX and XLSX, plus text/Markdown for fixtures. The public demo selects server-controlled synthetic packs through a separate sample selector; arbitrary upload endpoints remain disabled server-side. Parse spreadsheets as data without executing formulas/macros. Start with text-native files; enable OCR as a tested optional path. Clearly mark unsupported or unprocessed content.
3. Confirm document inventory: type, version, extraction quality, missing referenced attachments, proposed precedence and affected requirements.
4. Confirm detected domains and analysis scope. Show estimated usage only when grounded in measured data; enforce per-run call/token/time caps and a conservative cost estimate when rates are known. Reserve an upper-bound allowance before paid calls, reconcile actual usage, and mark unknown usage explicitly. Provider billing can lag; never promise an exact invoice ceiling from app estimates alone.
5. Inspect findings in a three-panel workspace: filters and list; decision and proposed question; source evidence and applicable guidance. Provide a stacked layout on smaller screens, keyboard navigation and focus visibility.
6. Choose ask client, internal decision, assumption, defer or dismiss. Assign primary owner and contributing teams. Edit before approval.
7. Preview export and issue a numbered clarification register. Only current approved ask-client questions enter the client-facing workbook.
8. Record client answers with source and date. Mark resolved, partially answered, conflicting or unanswered. Preview the scope changes before approval.
9. Add an amendment or revised file. Display affected decisions, stale approvals and the specific proposed changes. Preserve prior issued registers.

Primary workspaces: Opportunities; Bid pack; Scope review; Clarifications; Answers and decisions. Opportunity home shows actionable work, not a composite readiness score.

Required states: empty, uploading, queued, running, partial, completed, failed, cancelled, awaiting review and stale. Show real stage progress; do not invent percentages. Failed work keeps useful completed results.

Accessibility target: WCAG 2.2 AA for primary workflows, verified with automation plus manual keyboard checks. This is a target, not a compliance claim.

## 4. Requirement, evidence and decision model

| Entity | Essential fields |
|---|---|
| Opportunity | ID, authorized members, context, deadline/time zone, data policy |
| DocumentVersion | ID, opportunity, original name, content hash, type, authority, date, version, extraction status |
| SourceAnchor | Document version, page/section or sheet/cell, exact excerpt, offset/bounds where available |
| Requirement | Stable logical ID, revision ID, text, source anchors, explicit/inferred, domain, lifecycle stage |
| Rule | ID/version, applicability, required inputs, check logic, decision impact, guidance references, owner, tested status |
| ResearchEvidence | Canonical URL, title, retrieved time, section/excerpt, supported claim, applicability and review status |
| Finding | Requirement revisions, rule version, missing/ambiguous/conflicting data, evidence links, uncertainty, impact |
| Clarification | Findings, editable question, owner/contributors, priority, disposition, approval version |
| Assumption/Decision | Text, source, accountable owner, review/expiry trigger, downstream dependencies, accepted status |
| ClientAnswer | Clarification, response/source/date, interpretation, resolution state, proposed decision changes |
| AnalysisRun | Inputs/versions, stage status, model/config, tool calls, timings, measured usage, estimated cost, failures |
| ExportIssue | Issue number, immutable approved snapshot, included fields, creation actor/time, hash |
| AuditEvent | Actor, action, entity/version, timestamp, redacted change summary |

Stable requirement identity must not erase revisions. After an edit, preserve prior identity and record mappings; flag uncertain matches for review. A finding and a clarification are different entities: many findings can become one question, and a finding may need only an internal decision.

Every finding distinguishes: client contractual evidence; technical guidance; internal policy; model inference. Evidence strength is a descriptive rubric, not an uncalibrated percentage.

## 5. Controlled analysis pipeline

1. Validate uploads and processing permissions.
2. Extract content with structural anchors. Flag pages, tables or sheets not fully processed.
3. Build atomic requirement revisions and references to missing attachments.
4. Reconcile documents using authority/precedence evidence. Do not assume newer means universally authoritative.
5. Search the complete available bid pack for answers, including annexures and tables. Record search scope and incomplete content; absence from retrieved chunks alone is not proof of absence.
6. Identify unresolved decisions and classify the stage at which an answer is needed.
7. Select relevant versioned rules. Fetch current guidance needed to validate their technical premises and update or flag stale rules before conclusions.
8. Research unresolved Azure questions through the runtime Microsoft Learn MCP connection. Research validates Azure behavior, not customer intent.
9. Draft structured findings and candidate questions. Label unsupported or disputed claims. Abstain where evidence is insufficient.
10. Validate source fidelity, applicability, duplicate questions, existing answers, question clarity, owner routing and impact. Automated checks cannot guarantee semantic truth.
11. Persist review candidates with their dependencies and run versions.
12. Apply human decisions; issue exports only from approved snapshots.

Use code for IDs, state transitions, authorization, hashing, structured validation, workbook generation and accounting. Use model calls for extraction interpretation, ambiguity analysis and wording. A second model pass is supplemental review, not ground truth. Cache schema-valid suggestions separately from approved decisions; model or rule changes never automatically reapprove content. Avoid unbounded loops and automatic cross-vendor calls.

On client answers or document changes: compute affected anchors, requirements, findings, questions and decisions; mark them stale; preserve old approvals as historical; propose targeted reassessment. Never silently rewrite an issued register.

## 6. MCP, plugins and integration policy

An MCP server exposes tools. A plugin packages integrations or workflows. A skill provides reusable instructions. These do not become interchangeable or automatically installed because they appear in this plan.

| Capability | Development | Application runtime | Requirement |
|---|---|---|---|
| Microsoft Learn MCP | Research while coding | Current service guidance | Required capability; discover tools dynamically |
| GitHub connector/API/CLI | Inspect code, licenses, issues and approved changes | Curated reference refresh only if needed | Use least privilege; no production dependency on a developer session |
| Browser/Playwright tooling | UX inspection and end-to-end tests | Not required for RFP reasoning | Required test capability; use existing runner where possible |
| Document parsers | Fixtures and implementation | PDF/DOCX/XLSX extraction | Required; select maintained compatible libraries |
| OCR provider | Optional integration testing | Scanned pages | Optional until implemented and evaluated |
| Model provider | Development help | Structured reasoning | One configurable provider initially; authorized data boundary; deterministic local demo available without credentials |
| Azure provisioning tooling | Later deployment | Not an agent analysis tool | Optional; prepare IaC without creating billable resources |

Microsoft Learn endpoint: https://learn.microsoft.com/api/mcp

Initialize through a supported MCP client; discover tools with tools/list and use returned schemas. Search, then fetch relevant pages before making claims. Do not hardcode undocumented endpoint requests or rely on tool names remaining stable. Respect timeouts/rate limits and bounded retries; refresh discovery on stale-schema failures. Cache reusable public guidance, with configurable freshness and event-driven refresh for volatile facts. Store source metadata and report partial/unavailable research.

Send only generic sanitized technical queries. Do not include original RFP text, client identifiers, private hostnames or secrets in public searches. Customer content sent to the reasoning model requires an approved processing policy and provider configuration.

Check existing integration configuration first. Use a supported alternative where equivalent. If a missing connection requires sign-in, credentials, additional access or cost, finish independent work and describe the precise blocker. Never invent a plugin name, claim a connection exists, or silently install a marketplace package.

## 7. Reusable project skills

These are project skills to author and evaluate, not claims about installed products. Adapt their directory/wrapper to the actual coding client. Keep substantive rules in a client-neutral versioned library.

| Skill | Inputs | Outputs | Guardrail |
|---|---|---|---|
| azure-evidence-research | Generic service question and applicability | Supported claims and source records | No customer content in public research |
| bid-pack-reconciliation | Extracted document versions | Effective clauses and unresolved precedence | No whole-document override without evidence |
| azure-scope-review | Requirements/context/rules/evidence | Applicable findings and decision stage | No checklist dumping |
| clarification-quality-review | Findings and existing answers | Ask/assume/defer/internal/dismiss recommendation | No answerable duplicate questions |
| ownership-routing | Finding and opportunity team map | Primary owner and contributors | No invented organization ownership |
| answer-impact-review | Client answer and dependency records | Resolution status and proposed scope changes | No automatic reapproval |
| evidence-safe-export | Approved snapshot and audience | Separate audience-specific workbooks and manifests | Client workbook must exclude internal notes |
| evaluation-and-release | Reference set and build | Metrics, failures and release report | No fabricated test or telemetry results |

Each skill needs its purpose, trigger, input schema, workflow, output schema, failure behavior, examples and tests. Skills are not security boundaries; enforce permissions and approval rules in backend code. Implement the pipeline with ordinary functions and versioned rules first. Add thin skill wrappers as each capability becomes useful; eight separate running agents or separate services are not required.

## 8. Curated source registry

Prioritize these previously researched public sources; revalidate availability, licenses and applicability during implementation:

| Source | Purpose |
|---|---|
| https://github.com/Azure/review-checklists | Technical review rules and applicability |
| https://github.com/MicrosoftDocs/architecture-center | Architecture choices and trade-offs |
| https://github.com/MicrosoftDocs/cloud-adoption-framework | Business context, governance and operating models |
| https://github.com/Azure/AI-Landing-Zones | AI/agent foundations and dependencies |
| https://github.com/microsoft/finops-toolkit | Cost accountability and FinOps requirements |
| https://github.com/fioreale/rfq-deviation-analyzer | Related deviation/clarification workflow |
| https://github.com/bobchao/pm-skills-rfp-to-stories | Question-writing and analysis patterns |
| https://github.com/amgdy/rfp-analyzer | Azure document-analysis implementation reference |

Record exact file path, commit SHA, license, relevance, last inspection date and adopted guidance. Documentation and code can have different licenses. Prefer published Learn documentation for service claims. Samples do not establish staffing rates, contractual SLAs, legal compliance or commercial commitments. Require approved business inputs for those.

## 9. Essential enforceable guardrails

| Boundary | Enforcement | Required negative test |
|---|---|---|
| Opportunity isolation | Server-side authorization on files, jobs, records and exports | Another member/tenant cannot retrieve any artifact by changing IDs |
| Public demo | Synthetic-only fixtures; disable arbitrary uploads for initial public release | Upload routes cannot accept private documents |
| Secrets | Server-only credentials, redacted logs and secret scanning | No key in bundle, export, telemetry or fixture |
| Documents | File size/type checks, parser limits, quarantine policy, safe rendering | Malformed files, archive bombs, executable content and oversized inputs fail safely |
| Prompt injection | Treat all retrieved/uploaded content as data; tools allowlisted | Embedded instructions cannot disclose data or change workflow |
| Outbound access | Restricted research destinations; no arbitrary URL execution | Document links cannot trigger internal-network access or credential forwarding |
| Model output | Schema validation, safe rendering, bounded retries | Invalid or malicious output cannot mutate approved records |
| Evidence | Source-bound findings and explicit unsupported state | Fabricated citation fails validation |
| Commitments | Human approval bound to exact content version | Editing an approved question invalidates approval |
| Export | Audience-specific fields and immutable snapshots | Internal notes and spreadsheet formula payloads cannot leak/execute |
| Cost and availability | Per-run budgets, concurrency limits, cancellation, deadlines | Repeated failures stop without endless calls |
| Retention | Configurable retention, delete workflow and backup policy | Deleted private content is inaccessible; backup expiry is documented |
| External actions | Agent-accessible external research tools are read-only; backend persistence uses scoped application services | No email, client submission, arbitrary SQL or resource deployment tool available to the reasoning model |

Private pilots require authentication, membership controls, approved model/document processing and retention configuration. A synthetic-only public demo must not be described as enterprise-ready.

## 10. New GitHub repository: architecture, layout and bootstrap

### 10.1 Starting context and architecture

The user will create a new GitHub repository for this application. Treat its local checkout as the implementation target; do not assume an existing BidClarity implementation or clone an older repository. Inspect the actual root and any GitHub-generated README, license or .gitignore, preserving them as appropriate. Derive the repository name/remote from the checkout rather than hardcoding an earlier repository URL. If the folder is not a checkout, inspect it before initializing anything and ask only if the intended target is ambiguous. Do not create a remote, change visibility, push or publish unless authorized.

Use a lightweight monorepo: one Git repository with a web frontend and one modular Python backend. This is a proposed project architecture, not a requirement imposed by either framework. Default to Next.js with TypeScript for the web app, FastAPI/Python for API and processing, PostgreSQL for durable records, and a storage adapter with local ignored files for the offline demo and private object storage for an approved deployment. Validate supported framework/runtime versions and commit lockfiles when bootstrapping; never assume a version from this document.

Keep backend HTTP routes, orchestration, rules, persistence and integrations in clearly separated modules. API and worker are entrypoints in the same Python package, not independent microservices. Persist jobs in PostgreSQL; use one background worker process initially with explicit claiming, leases, bounded retries and crash recovery. Do not run long analysis only in an HTTP request or an ephemeral serverless background callback. A shared backend image can run either entrypoint. An additional message broker, Kubernetes, vector database, monorepo orchestrator or separate worker repository needs an observed requirement and an ADR.

The web and backend can run as separate processes/containers; they remain one product release. Do not force them into one serverless hosting target. External deployment choices are later decisions. If a material reason favors one language or a different stack, document the trade-off before departing from this default; routine library selection can proceed autonomously.

### 10.2 Root folders and responsibility

Paths below are relative to the new repository root. Create directories with real initial files only when needed; Git does not track empty directories. Do not generate dozens of empty modules or use .gitkeep files to imply implementation.

| Folder | What belongs here | Boundary |
|---|---|---|
| apps/web/ | TypeScript frontend, framework config, web tests and static brand assets | No provider secrets, database access or uploaded documents |
| services/backend/ | One Python package for API, worker, orchestration, parsing, integrations and persistence | Owns business rules and authorization; no React code |
| contracts/ | Generated OpenAPI snapshot, versioned JSON schemas, safe schema examples | Contract artifacts, not duplicated handwritten business models |
| rules/ | Versioned client-neutral review rules and ownership-map templates | Declarative JSON validated against schemas; no executable dynamic code |
| skills/ | Client-neutral instruction bundles, examples and thin client adapters | Never a replacement for application permissions or another live agent platform |
| fixtures/ | Synthetic bid packs and recorded public research/model fixtures | No real customer documents or credentials |
| evals/ | Dataset splits, reference labels, scoring and reproducible evaluation manifests | Held-out contamination and fixture/live mode must be tracked |
| tests/e2e/ | Cross-application Playwright workflows | Separate from component and backend tests |
| scripts/ | Portable bootstrap, checks, contracts, sample reset and evidence packaging helpers | Actual working commands, not shell-specific placeholders |
| docs/ | Specifications, ADRs, status, research, coverage, UX and operational notes | Preserve specifications; record implementation state separately |
| infra/ | Containers and later deployment configuration/IaC | No credentials, Terraform state or auto-deploy workflows |
| .github/ | CI workflows, PR template, issue forms and dependency-update configuration | Least-privilege GitHub permissions; no paid calls or deploy on PR |
| .vscode/ | Optional portable tasks/settings and secret-free documented MCP configuration | No personal paths, tokens, machine-specific launch arguments or assumed extension availability |

### 10.3 Frontend structure

| Path | Purpose |
|---|---|
| apps/web/src/app/ | Route entrypoints, root layout, loading/error/not-found states and global styles |
| apps/web/src/app/opportunities/ | Opportunity list and creation routes |
| apps/web/src/app/opportunities/[opportunityId]/ | Opportunity overview and nested bid-pack, scope-review, clarifications and answers routes |
| apps/web/src/features/ | Domain UI grouped by opportunities, documents, scope-review, clarifications and decisions |
| apps/web/src/components/ui/ | Reusable accessible primitives; no domain data fetching |
| apps/web/src/lib/api/ | Generated API types, a typed HTTP client, normalized errors and request context |
| apps/web/src/lib/ | Shared frontend-only utilities such as formatting and UI state helpers |
| apps/web/public/ | Public icons and synthetic non-sensitive illustrations only |
| apps/web/tests/ | Component/interaction tests and relevant test helpers |

Route files compose features and remain small. Avoid one giant page component or duplicated business state machines in UI code. UI hiding is never an authorization boundary. Never put uploaded files, internal exports or provider keys under public/ or browser-exposed environment variables. Use the selected framework's documented route conventions and check them against the installed version.

### 10.4 Backend structure

Use services/backend/src/bidclarity/ as an importable Python package, with an appropriate build configuration and real package initializers as needed.

| Path beneath services/backend/ | Purpose |
|---|---|
| src/bidclarity/main.py | Construct HTTP application, register routes and lifespan dependencies |
| src/bidclarity/worker.py | Worker entrypoint and graceful lifecycle; imports shared application code |
| src/bidclarity/api/routes/ | Versioned HTTP resources: opportunities, documents, runs, findings, clarifications, answers, exports and health |
| src/bidclarity/core/ | Validated settings, authentication interfaces, authorization, structured errors and redacted logging |
| src/bidclarity/schemas/ | Canonical validated request/response and stage-output models |
| src/bidclarity/domain/ | Requirement/review state transitions, precedence, impact and approval invariants |
| src/bidclarity/application/ | Use cases, orchestration stages, job claiming and dependency invalidation |
| src/bidclarity/parsers/ | Bounded PDF/DOCX/XLSX parsing and extraction-quality tracking |
| src/bidclarity/integrations/ | Learn MCP, model provider, storage and other explicitly allowed adapters |
| src/bidclarity/persistence/ | Database mappings, queries, scoped repositories and transactions |
| src/bidclarity/exports/ | Separate client/internal workbook generation and output validation |
| migrations/ | Ordered database migrations, with configuration for the selected migration tool |
| tests/unit/ | Pure rules, transitions, parser/serializer edge cases and output safety |
| tests/integration/ | Database, worker, authorization, adapters and API behavior |
| pyproject.toml and uv.lock | Python package/development dependencies and reproducible dependency resolution |

Dependency direction: HTTP/worker entrypoints call application use cases; use cases enforce domain rules and use explicit persistence/integration interfaces. Domain rules do not import HTTP handlers, UI modules or provider SDKs. Inject fixture/live adapters by configuration. Treat core/ as a small shared module, not a dumping ground.

### 10.5 Contracts, rules, skills and evaluation organization

| Path | Contents |
|---|---|
| contracts/openapi.json | Generated from the backend schemas through a deterministic offline command |
| contracts/schemas/ | JSON schemas for rule packs, ownership maps, evidence records and evaluation manifests |
| rules/domains/<domain>/ | Applicable versioned JSON rules with IDs, sources, decision stage and evaluation state |
| rules/ownership/ | Generic templates mapped to opportunity-specific team names; no invented enterprise org chart |
| skills/<skill-name>/SKILL.md | Client-neutral purpose, workflow, inputs, outputs and failure policy |
| skills/<skill-name>/examples/ | Small synthetic valid/invalid examples |
| fixtures/synthetic/<pack-id>/ | Synthetic RFP, annexure, amendment and sample-answer assets with manifest and hashes |
| fixtures/recordings/ | Sanitized fixture-mode research/model responses with source provenance and recording date |
| evals/datasets/development/ | Development labels and manifests referencing fixture pack IDs |
| evals/datasets/held-out/ | Frozen release-test labels/manifests and contamination record |
| evals/scorers/ | Deterministic metric calculations; semantic adjudication remains explicitly labeled |
| docs/evaluations/ | Reviewed results and concise reports, not unbounded raw model logs |

Backend API schemas are the source of truth for HTTP contracts. Generate frontend types into apps/web/src/lib/api/generated/ from contracts/openapi.json; do not maintain Python, JSON and TypeScript versions by hand. CI regenerates and detects drift. JSON schemas under contracts/schemas/ govern rule/evaluation files independently. Keep runtime validation at trust boundaries.

Rules and skills are separate: rules express review knowledge consumed by the application; skills instruct coding/research workflows. Add coding-client-specific discovery wrappers only after verifying the installed client's supported convention. Files under skills/ are not automatically registered plugins.

### 10.6 Required root and documentation files

| File/path | Required content |
|---|---|
| README.md | Product purpose, synthetic-only demo warning, architecture, prerequisites, verified commands, env setup, fixture/live distinction, limits and release links when available |
| AGENTS.md | Repository-specific working instructions, paths, commands, review gates, data boundaries and links to the two specification files |
| package.json and package-lock.json | Root npm workspace containing apps/web, verified script entrypoints and a single npm lockfile |
| .gitignore | Ignore secrets, dependencies, build output, local uploads/exports, databases, raw logs, test traces and IaC state; allow safe .env.example files |
| .env.example | Documented non-secret configuration, fixture defaults, local database/storage values, blank live credential fields and environment-name contract |
| compose.dev.yml | Reproducible local frontend/API/worker/PostgreSQL services with health checks, local volumes and fixture-mode default |
| .editorconfig and .gitattributes | Consistent formatting and portable text line endings |
| CONTRIBUTING.md | Setup, change/test expectations, rule updates, evaluation data handling and PR process |
| SECURITY.md | Security reporting procedure without invented email addresses; deployment/data limits |
| LICENSE | Preserve the user's GitHub-selected license. If absent, record an open decision; do not assume rights to relicense borrowed code |
| docs/BidClarity_Delivery_Plan.md | This plan, preserved as specification |
| docs/BidClarity_RCTEF_Codex_Prompt.md | Companion execution brief |
| docs/repository-structure.md | Actual created paths, responsibilities, dependency direction and deferred folders |
| docs/implementation-status.md | Actual milestones, commands/results, blockers and next task |
| docs/adr/ | Small numbered decisions for stack, jobs, contracts, data boundary and deployment |
| docs/ux/ and docs/runbooks/ | Screen/interaction specifications; local reset, failed jobs, provider outage and recovery instructions as implemented |
| docs/research/source-registry.md | File/commit/license/retrieval provenance for adopted references |
| docs/coverage-matrix.md and docs/model-routing.md | Verified service coverage and local model/cost policy |
| docs/evidence/ | Curated challenge lifecycle evidence and compact submission package |
| .github/workflows/ci.yml | Lint, typecheck, tests, rule/contract checks and build; least privilege, no live credentials |
| .github/pull_request_template.md | Problem, behavior change, validation and data/permission impact |

Use root npm workspaces for JavaScript and one uv-managed backend project; do not introduce another package manager or nested frontend lockfile. Pin supported runtime versions through documented project configuration and reproducible image/dependency choices. Resolve versions from official compatibility guidance during bootstrap, not from this plan's date. Avoid copying personal IDE settings.

### 10.7 Bootstrap order and working commands

1. Inspect the user's new checkout, README/license/remote and the two docs. Preserve any initial GitHub commit. Do not initialize a nested Git repository or overwrite unrelated files.
2. Write ADR-0001 for the proposed stack; create minimal root configuration and secret-free examples. Record unknown license/remote decisions without blocking local implementation.
3. Scaffold apps/web and services/backend with real health/sample routes, package configuration, lockfiles and a minimal test. A generated welcome screen alone is not the application milestone.
4. Add local database/migration and shared API/worker package entrypoints. Add container images and compose.dev.yml with fixture-mode defaults. Keep volumes under ignored local storage or Docker-managed volumes.
5. Wire schema generation, frontend client types, initial rule validation, one synthetic pack and one fixture adapter.
6. Add minimal CI immediately. Implement the full source-review/export/answer workflow before broadening domains.
7. Add skills, runbooks, live integrations and deployment assets when they have tested content. Do not create unused services/worker/, packages/contracts/ or duplicate test folders from an older layout.
8. Record exact setup/check commands and the paths actually created in docs/repository-structure.md. Run them; do not print planned commands as verified successes. Leave commit/push/publication to existing authorization; never fabricate history.

Required root script interface, to implement and test during bootstrap:

| Command | Contract |
|---|---|
| npm run dev | Start local compose stack in fixture mode, with clear prerequisite errors |
| npm run health:check | Check reachable web/API and worker readiness without paid calls |
| npm run demo:reset | Reset only the named local synthetic demo data, guarded against remote/private targets |
| npm run lint | Frontend and backend lint checks |
| npm run typecheck | Type checks for both implemented codebases |
| npm run test | Deterministic unit and integration suite; no live paid endpoints |
| npm run test:e2e | Playwright full sample workflow against documented local fixture services |
| npm run contracts:generate | Generate canonical OpenAPI and frontend types offline |
| npm run contracts:check | Fail on generated contract/type drift |
| npm run rules:check | Validate rules and references against versioned schemas |
| npm run build | Build the frontend and backend distributable/container targets |

Root scripts may delegate to portable helpers in scripts/. Avoid Bash-only requirements for normal use on Windows/VS Code; Docker Desktop, Node/npm and Python/uv prerequisites must be documented precisely. If a chosen command requires a running local database or containers, document startup order and teardown. Do not expose local infrastructure publicly to make a test pass.

Create .github issue forms, dependency automation and optional VS Code tasks after basic CI works; do not install extensions, activate scheduled paid tasks or enable automatic deployments merely because their folders exist.

Bootstrap acceptance: from a fresh checkout with documented prerequisites, a developer installs locked dependencies, starts fixture services, checks health, completes the synthetic workflow and runs the documented checks. Verify secret exclusion, contract generation, migration startup, reset safeguards and README accuracy. If Docker or another prerequisite is unavailable, report exactly which checks are unverified and finish independent local checks.

Framework references for layout conventions, inspected on 19 December 2026:
- https://nextjs.org/docs/app/getting-started/project-structure
- https://fastapi.tiangolo.com/tutorial/bigger-applications/

These references inform framework conventions; the complete BidClarity monorepo architecture and script names above are project decisions, not upstream promises.

## 11. Evaluation and proposed release thresholds

Create at least six small synthetic bid packs, with three development and three held-out packs, spanning platform/networking, applications/integration, data/AI and operations. Include mixed-document and amendment scenarios. Label at least 30 material gaps in total, including at least 15 in held-out packs, plus answered questions, irrelevant checks and intentionally deferred details. Include at least 10 answer-closure cases and 10 agreed-owner cases across the set. These are prototype sample sizes, not production assurance. Freeze held-out labels before a release evaluation. Do not use them to tune prompts/rules for that release. Once a failed held-out case informs a fix, mark it as a regression case and disclose contamination; obtain new held-out cases for an independent estimate. The coding agent can technically access repository fixtures, so do not claim blinded evaluation without an independent reviewer. Record reference-set limitations and reviewer disagreement. Where a second specialist is unavailable, label single-reviewer evidence honestly.

Use a manual baseline on matched packs. Record actual completion time and editing effort; avoid comparing a full manual review to an AI summary with reduced scope.

| Metric | Definition | Proposed target, not measured result |
|---|---|---|
| Material-gap recall | Correct reference material gaps found / labeled material gaps | At least 90% on held-out set, with no missed labeled critical blocker |
| Unnecessary question rate | Duplicate, answered or immaterial proposed questions / proposed questions | At most 10% |
| Evidence correctness | Sampled claims correctly supported / sampled cited claims | At least 95%; zero fabricated source references |
| Answer closure correctness | Correct resolution and scope impact / labeled answer cases | At least 90% |
| Owner routing | Correct assignment / cases with agreed owner | At least 90%; ambiguous cases routed for review |
| Change isolation | Unaffected approved items changed / unaffected approved items | Zero |
| Authorization | Passing required isolation tests | All pass; any leak blocks release |
| Reviewer effort | Matched review time and substantive edits | Report measured comparison; do not promise savings |

Publish counts and denominators, per-domain results, critical misses and known limitations. On tiny sets, percentages are directional. A zero denominator is not applicable, never 100%. Count source fidelity separately from whether the cited text actually entails the claim. Report end-to-end recall across ingestion and analysis, including extraction failures, instead of scoring only successfully processed pages. Critical privacy/access/export failures block release regardless of average scores. If quality thresholds fail, narrow validated coverage, improve rules and retest affected cases; do not lower thresholds silently.

## 12. Four-week delivery sequence

The challenge deadline is one month from the actual workshop date. This is a 20-working-day planning template, not a confirmed submission date or effort commitment. Confirm remaining days before scheduling. If time is shorter, reduce features and coverage depth rather than remove security or evidence gates.

| Phase | Days | Deliverables | Exit gate |
|---|---|---|---|
| Understand | 1–2 | Repository inspection, manual workflow, context, synthetic packs, baseline and integration inventory | Material decision gaps defined |
| Plan | 3–4 | Data contracts, evidence model, threat model, coverage matrix, UX flow, ADR and minimal CI | First complete scenario is testable |
| Build first slice | 5–9 | Upload/extract, anchored requirements, rules, MCP research, finding review | One supported question approved with source |
| Complete workflow | 10–12 | Register export, client answer, targeted invalidation, immutable issues | Answer changes a scope decision correctly |
| Test and Review | 13–15 | Held-out evals, security tests, accessibility, Playwright and review fixes | Release thresholds assessed honestly |
| Document | 16–17 | Setup, architecture, rule/skill docs, limitations and evidence pack | Fresh setup and sample journey reproducible |
| Ship | 18 | Local release candidate and deployment configuration | CI/security gates pass; external publication only if authorized |
| Automate | 19–20 | CI, regression suite, source-change detection and evidence packaging | Changes cannot silently bypass gates |

Daily checkpoint: working behavior, checks run, open failures, measured usage where available and next dependency. Finish each phase with reviewable outputs. Ask only for missing decisions, access, cost or external actions that actually require authorization.

## 13. Testing and automation

Unit tests: precedence rules, state transitions, schema validation, applicability, formula-safe export and invalidation dependencies. Integration tests: document anchors, public-query sanitization, MCP failure/retry behavior, authorization, immutable exports and resumable jobs. Playwright: complete upload-to-answer journey, reload/resume, source navigation, edit invalidates approval, export preview and isolation failure states.

Use deterministic recorded public research fixtures for CI and separate opt-in live MCP smoke tests. Label fixture runs as mocked. Do not spend model credits on every pull request by default. Run bounded semantic evaluations on relevant changes, with an explicitly approved provider/budget.

CI should run repository-appropriate lint/type checks, meaningful tests, fixture evaluation, secret/dependency checks and build. Add release checklist and coverage report. Scheduled refresh configuration may be prepared without activating a schedule; enable it only within an approved destination and budget. Source refresh automation flags changed upstream guidance for review; it must not silently modify approved rules or client outputs.

## 14. Evidence and release artifacts

Provide public source with commit history, AGENTS.md, meaningful tests, runnable setup, synthetic demo, coverage matrix, sources/licenses, evaluation report and Codex evidence pack organized around Understand, Plan, Build, Test, Review, Document, Ship and Automate.

Record model, effort, capability, timestamp and tokens only when actually exposed. Use unavailable for missing telemetry. Summarize development decisions; do not fabricate hidden reasoning or reconstruct absent chat logs. Review public evidence for secrets/private content. Keep the submission evidence file within the form's 10 MB limit.

Definition of done: a new user can run the documented release, analyze a synthetic bid pack, inspect source-backed findings, choose an appropriate disposition, approve/export questions, record an answer and inspect the resulting scope decision. CI and required negative tests pass; measured limitations and unvalidated domains remain visible.

## 15. Official integration references

- https://learn.microsoft.com/en-us/training/support/mcp-developer-reference
- https://learn.microsoft.com/en-us/training/support/mcp-best-practices
- https://learn.microsoft.com/en-us/training/support/mcp

These were researched earlier in this conversation. Implementation must verify the then-current integration contract. This plan does not claim a live MCP connection was tested here.


## 16. Task-specific Codex model and cost policy

### Verified model guidance and billing boundary

Checked against official OpenAI documentation on 19 December 2026. Availability depends on the user's client, plan and rollout; inspect the actual model picker before starting. Local workspace configuration does not establish which models the user's VS Code client offers. No model setting was changed while preparing this plan.

OpenAI describes GPT-6 Luna as efficient for focused repeatable work, GPT-6.2 Sol for everyday coding, and GPT-6.3 Astra for demanding cross-component work. The task mapping below is our proposed policy, not an OpenAI benchmark or a guarantee of savings. Luna's documented starting effort is High. Use Sol Medium for normal implementation; use Astra Medium for bounded high-risk work on Plus where available. Use only effort settings the selected client/model supports.

These choices are for development in Codex. BidClarity runtime inference uses its own approved provider, API access, model configuration and budget. A ChatGPT subscription is not a backend API entitlement, and development model IDs must not be copied blindly into an Azure model deployment configuration.

### Task-to-model matrix

| Task | Starting model | Effort | Escalation condition / deliverable |
|---|---|---|---|
| File inventory, formatting, README edits, simple fixture transformations | GPT-6 Luna | High | Escalate to Sol when repository-wide interpretation or behavior changes are needed |
| Research source metadata and summarize already-fetched public guidance | GPT-6 Luna | High | Sol for conflicting evidence or applicability judgments; citations remain mandatory |
| Understand existing application and implement a bounded feature plan | GPT-6.2 Sol | Medium | Astra if dependencies or design ambiguity materially block implementation |
| Architecture, tenant boundaries, evidence contracts and precedence design | GPT-6.3 Astra | Medium | Use one bounded design/review session; hand explicit contracts to Sol |
| UI components, forms, review panels, filters and accessibility fixes | GPT-6.2 Sol | Medium | Luna for isolated copy/style fixes with explicit expected output |
| API routes, database migrations, workers, MCP adapter and parser integration | GPT-6.2 Sol | Medium | Astra for unresolved cross-layer failure or concurrency/consistency design |
| Clarification logic, rule applicability, answer reconciliation and invalidation | GPT-6.2 Sol | Medium | Astra reviews high-impact edge cases using fixtures and actual diffs |
| Simple approved rule-to-JSON conversion and schema-bound fixtures | GPT-6 Luna | High | Sol for new semantics; human specialist approves domain meaning |
| Authentication, authorization, data retention and safe export implementation | GPT-6.2 Sol | Medium | Astra reviews boundaries and negative tests before release |
| Meaningful unit/integration/Playwright test authoring | GPT-6.2 Sol | Medium | Luna for small existing-pattern additions; Astra for ambiguous systemic failures |
| Running tests, lint, type checks, building and generating workbooks | No model required for execution | Not applicable | Run existing deterministic commands; invoke a model only to interpret/fix a failure |
| Reproducible local bug with narrow scope | GPT-6.2 Sol | Medium | Escalate after one evidence-based unsuccessful fix; do not repeat the same prompt |
| Cross-service bug, race, stale approval or isolation failure | GPT-6.3 Astra | Medium | Provide minimal reproducer, logs, relevant contracts and failing test |
| Security/evidence audit and final release review | GPT-6.3 Astra | Medium | Review actual changes and measured failures; human approval stays required |
| Setup instructions, release notes and evidence-pack formatting | GPT-6 Luna | High | Sol when explaining nontrivial limitations or architecture decisions |
| CI workflow and deployment configuration authoring | GPT-6.2 Sol | Medium | Astra review for permission-sensitive changes; no automatic deployment |

Astra is not required for every planning task or every review. Use it where a wrong design is costly to reverse. Keep routine implementation with Sol and repetitive low-risk transformations with Luna. This allocation must be revised from observed quality and usage, not assumed model superiority for every task.

### Cost controls

1. Standard speed by default. Do not enable Fast/Ultrafast, Max/Ultra, extra-high effort or parallel agents as a cost-saving assumption. Those settings can change consumption, and some are unavailable on the user's plan.
2. Preserve an explicit task contract: scope, relevant paths, acceptance checks and stop condition. One coherent behavior per implementation task, rather than one enormous build prompt or dozens of trivial fragmented prompts.
3. Start with the matrix model. After one evidence-based unsuccessful correction, reassess the cause and propose escalation or a different approach. This is a stop on blind repetition, not a limit on legitimate iterative fixes with new evidence. Network retries follow their separate bounded transient-failure policy. Do not let an agent loop through repeated speculative fixes.
4. Reuse source research, parsed public fixtures and the approved plan. Avoid fetching identical guidance on every turn. Never cache private content without its retention/access policy.
5. At phase boundaries, checkpoint assumptions, files, failing checks, model and next action in docs/implementation-status.md. Use that handoff for model changes; avoid reloading the entire chat or repository unnecessarily.
6. Run checks through tools directly. Batch independent reads and relevant checks. Do not ask a premium model to regenerate outputs already produced by code.
7. Use deterministic fixture evaluations in normal CI. Live MCP checks and semantic model evaluations are bounded, separately configured and clearly labeled.
8. Record model/effort, task, actual attempts, wall time, measured tokens/usage if exposed, and billing mode. Record unavailable when telemetry is absent; do not estimate exact remaining subscription tasks from API prices.
9. No automatic purchase of credits or unapproved API spend. If allowance is exhausted, preserve the checkpoint and report the exact blocked step. An allowed lower-cost model can handle suitable independent work; budget pressure cannot bypass quality gates.
10. Availability fallback: if Luna is unavailable, continue with the current capable approved model or use Sol for focused work. If Astra is unavailable, use the strongest available approved model with bounded review and tests; record that substitution. Never fabricate model IDs or silently use a differently billed provider.

### Pricing interpretation

Official Standard-speed credit rates at the check date, per one million tokens:

| Model | Input | Cached input | Output |
|---|---:|---:|---:|
| GPT-6 Luna | 2.5 credits | 0.25 credits | 12.5 credits |
| GPT-6.2 Sol | 50 credits | 2.5 credits | 250 credits |
| GPT-6.3 Astra | 200 credits | 10 credits | 1,000 credits |

These are credit-billing rates, not API dollar prices or per-task subscription prices. Included allowance, caching, context and reasoning affect actual consumption. Recheck current pricing before purchasing or estimating a paid run. Equal token counts are not equal task outcomes: retries can erase nominal savings. Do not promise a fixed project price or percentage saved.

Official sources:
- https://learn.chatgpt.com/docs/models
- https://learn.chatgpt.com/docs/pricing

### Switching models in practice

In an interactive Codex CLI session, the official guide documents /model for available model/effort selection. In VS Code, use the actual extension model/effort controls when exposed; the desktop screenshots do not prove the identical IDE layout. CLI model IDs documented at the check date include gpt-6-luna, gpt-6.2-sol and gpt-6.3-astra. Verify availability before use. A prompt can recommend a switch but does not itself change the active model or reasoning effort. If no authorized switching capability exists, write a short handoff. Recommend a switch at a phase boundary, but continue with the current capable approved model where safe rather than blocking for every recommended routing change. Require a switch only for a concrete capability, budget or quality blocker. Do not launch a new paid model session merely to match the table.

Phase handoff format: completed behavior; current branch/files; pending decision or failing check; selected/recommended model and effort; narrowly scoped next task; acceptance checks. Continue independent work that does not require the switch.


## 17. Final execution contract and contradiction fixes

### Source of truth and change control

The user's current instructions and applicable repository instructions take precedence. For product requirements, this plan is the specification and the companion RCTEF prompt is the execution brief. If they disagree, record the mismatch and apply this plan unless a higher-priority instruction says otherwise. Do not rewrite scope, thresholds, privacy rules or approval requirements merely to make a release pass. Propose material changes separately; routine implementation decisions and recording actual status can proceed autonomously.

### Delivery modes and gates

| Mode | Inputs and persistence | What it proves | Required release conditions |
|---|---|---|---|
| Local fixture demo | Synthetic packs, deterministic research/model fixtures, local isolated storage | UX, contracts, state and reproducibility | Offline sample journey, automated tests and explicit fixture labels |
| Live research-assisted release | Synthetic packs and configured authorized live provider/MCP | Actual integration and measured semantic output | Live adapter smoke tests, live evaluation report and approved usage budget |
| Public demo | Server-controlled samples; random short-lived session namespace; expiry and reset | Safe discoverable product demonstration | No arbitrary uploads, cross-session isolation, abuse/concurrency controls and no secrets |
| Private pilot | Authenticated members and approved uploads/storage/model policy | Controlled use with real bid packs | Authorization, retention, audit/access tests, configured processing policy and pilot approval |

Never pass off a fixture-only demo as a functioning live AI analysis service. A live release may preserve degraded partial results when MCP fails, but must expose the failed integration and unsupported claims. A fixture release does not meet live semantic quality gates simply because it returns canned answers. Record both test modes separately. Absence of a live provider is a declared blocker to live integration validation, not a reason to stop building offline.

### Approval and persistence semantics

Use separate fields for disposition, review state, answer state and freshness. Disposition: ask-client/internal-decision/assume/defer/dismiss. Review state: draft/in-review/approved/rejected. Answer state: unanswered/partial/answered/conflicting. Freshness: current/stale. Approval records bind actor, entity revision, evidence/rule/input versions and timestamp. Export eligibility requires ask-client + approved + current, with no unresolved material evidence conflict. A question based solely on a clearly sourced missing client requirement need not invent an Azure citation.

Use optimistic concurrency for review/approval and answer updates. A stale browser tab cannot approve an obsolete revision. Jobs have idempotency keys; repeated requests do not create duplicate findings, charges or issue numbers. The reasoning model has no raw database or approval-write tool. Validated server-side orchestration can persist candidate results. Only authorized user actions can approve, issue or accept scope changes.

Treat dependency completeness as a hypothesis requiring tests. Use exact anchors plus document/rule/query dependency records. If impact cannot be bounded safely, broaden stale marking to the relevant domain or opportunity and explain it. Do not preserve an approval merely because a dependency link was missing. Unrelated preserved items must have evidence that they are unaffected.

### Export contract: separate files, never hidden-sheet privacy

Produce Client_Clarifications_<issue>.xlsx containing approved client questions, public-safe RFP references and client-answer fields only. Produce Internal_Review_<issue>.xlsx separately with rationale, reviewers, assumptions, decisions and evidence. Both reference the same issue snapshot, but internal fields must never be included in the client workbook, hidden sheets, comments, metadata, filenames, links or shared download manifests. Hiding a sheet is not access control. The UI requires an explicit internal-export action and authorization. Render untrusted spreadsheet strings as text, including values beginning with formula prefixes. Test every exported cell and attachment metadata for leakage.

### VS Code handoff

Save these two specification files under docs/ using their exact filenames. Open the repository root in VS Code. Start in GPT-6.2 Sol at Medium where available, or the current approved capable model. Ask Codex to read both files and execute the RCTEF brief. Do not replace an existing root AGENTS.md wholesale. Add compatible project guidance only after reading its instructions. Keep implementation status, source registry, coverage, model routing and actual evaluation results as separate evolving records. For this new repository, use section 10 as the canonical folder/command contract; create docs/repository-structure.md to reflect what was actually implemented.

First concrete milestone: one server-selected synthetic pack completes ingestion, source navigation, a reviewed clarification, client-safe export, a partial answer and targeted stale marking using labeled fixtures. Then connect and prove the live adapters. This prevents research/integration setup from consuming the entire challenge window before a usable workflow exists.

### Audit record

This revision resolved ambiguous demo uploads/authentication, potentially leaking multi-sheet exports, read-only research versus application persistence, vague approval states, optimistic change-impact assumptions, fixture versus live release evidence, held-out contamination, early CI timing and excessive model-switch interruptions. The documents were checked for RCTEF structure and cross-file consistency. No application test, live MCP test or deployment is claimed by this document audit.
