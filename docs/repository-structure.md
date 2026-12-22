# Repository structure

This is the implemented first slice, not a map of future empty directories.

| Path | Responsibility |
|---|---|
| `apps/web/src/app` | Next.js routes, layout, loading/error states |
| `apps/web/src/features` and `components/ui` | Opportunity, review, answer and export UI; shared visual primitives |
| `apps/web/src/lib/api` | Typed browser client and generated OpenAPI types |
| `services/backend/src/bidclarity/main.py` and `worker.py` | FastAPI and worker entrypoints in one package |
| `services/backend/src/bidclarity/api`, `application`, `domain` | HTTP resources, use cases/jobs, review invariants |
| `services/backend/src/bidclarity/persistence`, `migrations` | Scoped SQLAlchemy records and ordered Alembic schema |
| `services/backend/src/bidclarity/parsers`, `integrations`, `exports` | Bounded fixture extraction, gated private PDF/DOCX/XLSX intake, recorded guidance and fixture workbooks |
| `contracts`, `rules`, `fixtures` | Generated HTTP contract, checked rule data, synthetic sample and recorded public guidance |
| `evals/datasets`, `evals/scorers` | Six agent-draft synthetic packs, labels, provisional hashes and validation code; no measured quality result |
| `tests/e2e`, `services/backend/tests` | Browser and backend fixture checks |
| `scripts`, `.github/workflows`, `infra` | Portable root commands, fixture CI, Pages preview, fixture and prepared private LAN container configuration |
| `docs` | Specification, ADR, progress, coverage and integration evidence |

Dependency direction: routes and worker call application use cases; use cases call domain logic and scoped persistence/integration code. Domain modules do not import routes or provider SDKs. Backend Pydantic models generate `contracts/openapi.json`, then `openapi-typescript` generates browser types. The single root npm lockfile and `services/backend/uv.lock` pin resolved dependencies.

Root commands: `dev` (fixture Docker Compose), `dev:local` (fixture SQLite), `dev:private` (gated local private intake), `private:admin`, `private:health`, `health:check`, `demo:reset`, `lint`, `typecheck`, `test`, `test:e2e`, `contracts:generate`, `contracts:check`, `rules:check`, `evals:check`, `research:smoke`, `research:job-smoke`, `build`, and `db:migrate`. See `README.md` and `docs/private-mode.md` for startup order. Private intake is separate from the fixture finding pipeline. The LAN Compose path remains unverified here.

Deferred capabilities are intentional: private automatic semantic analysis, answer reconciliation, OCR, parser stress review, key rotation and a tested LAN pilot are not implemented. A human-authored, source-linked clarification and client workbook path is present in the laptop private mode. The evaluation corpus exists but is agent-draft and not human-reviewed.
