# BidClarity working agreement

Read `docs/BidClarity_Delivery_Plan.md` (product specification) and
`docs/BidClarity_RCTEF_Codex_Prompt.md` (execution brief). Preserve user changes.

- Keep web code in `apps/web` and the shared API/worker package in `services/backend`.
- Domain code must not import HTTP routes or provider SDKs. Generate HTTP contracts.
- Default to synthetic fixtures. Do not accept private uploads or call paid providers.
- Bind approvals to revisions; scope every query; preserve immutable issued exports.
- Never push, deploy, create billable resources or expose secrets without authorization.
- Do not spawn parallel agents or change development models automatically.
- Run relevant root checks and record actual results and limitations in
  `docs/implementation-status.md`. Never describe fixture mechanics as semantic validation.

No license was present at bootstrap. The owner delegated the license choice on 2026-12-23; the selected repository license is in `LICENSE`.
