# Contributing

Read `AGENTS.md`, the delivery plan, and the execution brief before editing. Keep web code in `apps/web` and the shared API/worker in `services/backend`; preserve generated contracts by regenerating them from backend schemas. Add only synthetic, reviewable fixtures. Record source, rule version, expected decision stage, and evaluation state when adding a rule. A service-name match alone does not establish evaluated coverage.

Run the root lint, type, test, rules, contract, build, and browser checks relevant to the change. The CI workflow uses fixture data and must not call a paid provider. Document actual results and limitations in `docs/implementation-status.md`. Review changes to authorization, approvals, client exports, and data boundaries with negative tests before release. Do not add credentials, private bid documents, or generated local exports to Git.

Open a pull request describing behavior, evidence, checks, and data/permission effects. Do not push, deploy, or create billable resources without owner authorization. Repository source is under the [MIT License](LICENSE); contributors must have the right to submit their changes under that license.
