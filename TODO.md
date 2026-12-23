# BidClarity to-do

Updated: 2026-12-23. This list tracks implementation work; checked boxes require actual evidence in `docs/implementation-status.md`.

Current six-item pass: the first three private-pilot gates remain open pending a Docker-equipped host and client/operator decisions; the six-pack reference set and its independent review remain open; the repository license was selected and implemented. See `docs/private-pilot-readiness.md`, `evals/review-status.md` and the latest implementation-status entry. This pass used synthetic files only.

## Active laptop private-mode sequence (2026-12-23)

- [x] Enforce a Windows parser process memory limit with a Job Object; fail closed if the limit cannot be installed. A synthetic exhaustion child was blocked on this workstation.
- [x] Run the root lint, dual-platform typecheck, backend test, offline build and security check; record the results in `docs/implementation-status.md`.
- [x] Add a one-command clean-laptop setup path and verify approval and missing-key guards.
- [x] Exercise positive first-account setup in an isolated fresh checkout without altering the existing ignored private database.
- [x] Run a synthetic live folder-to-question-to-workbook smoke against the local frontend and backend without cloud services. Keep this browser test explicitly opt-in so fixture CI cannot use private uploads.
- [x] Run lint, dual-platform typecheck, contracts, backend tests, fixture browser tests, live synthetic browser smoke and repository security check; record commands, results and limits in `docs/implementation-status.md` and `CLAUDE.md`.
- [x] Review key, backup and deletion behavior in code and record the actual application boundary and residual risks.
- [x] Add and test a native Windows key-file ACL preflight: create new keys with restricted access before writing, reject inherited or unexpected readers on startup, and reject direct environment keys.
- [x] Run root lint, dual-platform typecheck, 49 backend tests, contracts, build, fixture browser suite and security check after the ACL change; record results and limits.
- [x] Protect and check a new native `.local` directory, and reject broad ACLs on an existing directory or private SQLite/WAL files without changing existing local data. Verified with a synthetic Windows test; the existing ignored `.local` was preserved.
- [x] Add a Windows host-side key and data-directory preflight for the prepared Docker LAN path. The synthetic Windows test passed; actual Docker and team-device validation remain separate.
- [x] Validate the private Compose configuration without starting containers, and document first-time LAN key creation before preflight. GitHub Actions run `51341470184` passed the config step and full workflow.
- [x] Write a synthetic two-account LAN acceptance runbook covering certificate trust, HTTPS health, before/after invitation access, owner-only deletion and cleanup. Runtime execution remains open.
- [ ] Validate the documented LAN startup on this Windows laptop after Docker is installed, with an internal certificate and a second device using two synthetic accounts. The current `.local` ACL also requires operator review; no LAN runtime test has passed.
- [ ] Agree device backup, key recovery, downloaded-copy deletion and Windows key-file access controls with the operator and client before real data. The public-safe decision worksheet is ready in `docs/private-pilot-readiness.md`.
- [ ] Obtain client processing approval before any real customer project folder is used; validate LAN HTTPS on actual team devices only if shared access is required. Approval has not been supplied.

## GitHub Pages request

- [x] Build a static synthetic Harbor introduction and browser-only review preview in `apps/web/pages-site`, with a Pages deployment workflow and a browser test.
- [x] Publish the Pages site and verify `https://upendra25312.github.io/BidClarity/`: deployment run `51093181016` passed, the public HTML and script returned HTTP 200, and app CI run `51093180812` passed. The full backend workflow remains local.

## Completed milestone: researched guidance boundary

- [x] Preserve the existing local fixture journey and baseline checks (22 backend tests, 3 browser tests in the 2026-12-20 checkpoint).
- [x] Add a backend Microsoft Learn MCP adapter that discovers tools, uses a fixed generic query, searches then fetches, bounds time/calls, and returns explicit unavailable/partial states.
- [x] Add fixture-only adapter tests and an opt-in live smoke command; keep default runs free of network/provider calls.
- [x] Run one live public Learn smoke check: two tool calls returned a source-validated recovery excerpt on 2026-12-20. The application pipeline still runs in fixture mode.
- [x] Record adapter checks, source provenance, and limits in the implementation and integration records.

## Next work

- [x] Validate fixture finding dependencies, exact recorded guidance and rule version; reject a forged citation in a negative test.
- [x] Persist public Learn source metadata in ignored local storage with configurable expiry, checked source fields and a page hash; reject expired/corrupt records and flag changed page hashes.
- [x] Live evidence in opportunities (public synthetic path):
  - [x] Stage a source-validated Learn result as a review candidate bound to a finding and source hash; keep it out of client exports.
  - [x] Stale only dependent clarification approvals when the source changes, preserving unrelated approvals and issued workbooks.
  - [x] Require a tenant-scoped, revision-checked reviewer decision before changing finding evidence; prevent pending candidates from being reapproved. Specialist role enforcement remains a private-mode prerequisite.
  - [x] Connect an explicit background refresh action to the adapter with bounded calls and test the complete path. Keep fixture analysis as the default.
    - [x] Add a tenant-scoped, revision-checked, idempotent refresh request and visible job status.
    - [x] Run the fixed public topic in a leased worker job, then stage only a validated result.
    - [x] Test the request-to-worker-to-review path with mocked public research, degraded research, cancellation and unchanged fixture defaults; regenerate contracts and record checks.
    - [x] Run an isolated live request-to-worker public Learn smoke: two search/fetch calls staged one candidate awaiting review. Human applicability review remains unverified.
- [ ] Create three development and three held-out synthetic packs with the plan's labels and contamination record; obtain human review before claiming semantic metrics. Packs and draft labels are complete; a second AI perspective pass inspected 30 gap sources and 12 answer cases, but human review remains open.
  - [x] Author six human-readable synthetic packs spanning platform/networking, applications/integration, data/AI and operations, including mixed documents and amendments.
  - [x] Add draft labels for 30 material gaps (15 held-out), answered/irrelevant/deferred cases, 12 answer-closure cases and 30 owner candidates. None is agreed by a human reviewer.
  - [x] Add dataset validation, provisional hashes and a contamination record; run checks without claiming semantic performance.
  - [x] Complete a documented AI presales perspective review of all six draft packs, correct identified labels, and record held-out edits. This is not independent human sign-off.
  - [ ] Obtain independent human review of labels and owner agreements before freezing a release reference set or measuring thresholds. Four cases needing adjudication are listed in `evals/review-status.md`; no AI pass counts as this sign-off.
- [x] Verify a fresh locked install and PostgreSQL path through CI or a suitable local environment.
  - [x] Verify isolated offline `npm ci` and `uv sync --locked` against the committed lockfiles without replacing workspace dependencies.
  - [x] Observe PostgreSQL migration/integration checks in GitHub Actions run `51089282074`; the step passed. Docker and PostgreSQL remain unavailable locally.
- [x] Verify full GitHub Actions after removing the forced offline backend build. Run `51090094409` passed locked installs, PostgreSQL, audit, build and three browser tests.
- [x] Publish the committed source to the owner-provided GitHub repository and verify `origin/main` at `061190b`. After the initial HTTP 403, the owner signed in as `upendra25312`; `git push -u origin main` succeeded on 2026-12-22. GitHub Actions was queued at verification time.
- [x] Choose and apply the repository license after the owner delegated the decision: MIT in root `LICENSE`, README and package metadata. GitHub identifies it as MIT; Actions run `51353915972` passed. Dependencies retain their own terms.
- [x] Record private-mode choices: separate team accounts over the LAN, laptop-hosted storage, delete on demand, no application backup, and an internal TLS certificate trusted by each device. The app still makes no model calls; the owner now permits an optional future Claude excerpt-processing path subject to client permission.
- [x] Build an opt-in private intake path with named accounts, project membership, encrypted local documents, bounded PDF/DOCX/XLSX extraction, download and deletion. Keep fixture routes and public Pages separate.
- [x] Verify the local private API and mocked browser path with synthetic documents. This does not validate a real LAN deployment or real client content.
- [ ] Obtain and record client processing permission and the actual approved host, users, retention and device backup policy before real client files are used.
- [ ] Validate the LAN stack on team devices: stable DNS and IP, Caddy internal certificate/root trust, firewall isolation, account separation, upload/download/deletion and recovery. Docker/Caddy were unavailable on this workstation.
- [x] Move private PDF/DOCX/XLSX extraction to a credential-free subprocess with a ten-second wall timeout, bounded output, and Unix CPU/address-space limits; reject failed or timed-out files without storing them.
- [x] Add a Windows Job Object committed-memory cap for the parser and exercise synthetic memory exhaustion on Windows.
- [ ] Review hostile-document handling, backup/key recovery and device security before a real client pilot.
- [x] Add laptop folder selection/drop, preserving safe relative document paths and showing skipped files and partial imports.
- [x] Add human-authored source-linked clarification drafts, revision-bound owner approval, digest-bound client preview and encrypted immutable XLSX issues; invalidate approvals when new documents arrive and remove derived records on deletion. Synthetic backend and mocked browser checks cover this path.
- [x] Choose the Claude assistance workflow: the owner selected both, with manual Claude Code use first and an optional in-app API path later. A subscription is not the app's API credential.
- [x] Create a synthetic manual Claude review pack, clearly invalid sample approval record and source-checking prompt; document how a person transfers reviewed questions into BidClarity. This does not test Claude output or the private uploader.
- [ ] Record the actual client approval scope for Claude processing before any real excerpts leave the laptop; the owner said approval exists but supplied only a request for sample data, so provider/account, permitted content, users, retention, region and expiry are still unverified.
- [ ] Design, build and evaluate the optional in-app Claude API/provider path with separate credentials and explicit data-flow controls; do not connect a subscription login to the app.
- [ ] Build and evaluate private automatic finding/answer-reconciliation assistance if a client-approved Claude API/provider, local model or defensible deterministic approach is chosen. Current questions are human-written and not semantically validated by the app.
