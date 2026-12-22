# Source registry — inspected 2026-12-20

Only the recorded recovery-guidance row is wired to a sample finding. No upstream repository code or checklist text has been copied into BidClarity.

| Source and exact path | Revision / license observed | Use and limit |
|---|---|---|
| [Microsoft Learn: business continuity and disaster recovery](https://learn.microsoft.com/azure/reliability/concept-business-continuity-high-availability-disaster-recovery), section `Disaster recovery requirements` | Recorded in `fixtures/recordings/recovery-guidance.json` on 2026-12-19; excerpt revalidated by development and backend MCP fetches on 2026-12-20. Latest backend page SHA-256: `b9e90ac09bb9dc6ba242806dc7eb167bbe31d1f178849c1f3a45cdc6458837bc`. | Wired to sample DR finding as a recorded fixture. Supports the statement that component or flow RTO/RPO values can differ; does not establish a client obligation. The main analysis pipeline does not use live MCP. |
| [Microsoft Learn: reliability targets](https://learn.microsoft.com/azure/well-architected/reliability/metrics), section `Define reliability and recovery targets` | Fetched via Microsoft Learn MCP on 2026-12-20; documentation terms must be checked separately | Related development research: workload recovery targets should be defined with business stakeholders. This page is not wired into a runtime finding. |
| [Azure/review-checklists LICENSE](https://github.com/Azure/review-checklists/blob/e193027afbdd1d4adf19ad3f09e6e67057b13bfe/LICENSE) | Head `e193027afbdd1d4adf19ad3f09e6e67057b13bfe`; MIT license file | Candidate source for later rule review; no rule text adopted or evaluated. |
| [Azure/AI-Landing-Zones LICENSE](https://github.com/Azure/AI-Landing-Zones/blob/5457cafe0579260a8e5263f023528715cdcd7363/LICENSE) | Head `5457cafe0579260a8e5263f023528715cdcd7363`; MIT license file | Candidate AI foundation reference; no file adopted. |
| [microsoft/finops-toolkit LICENSE](https://github.com/microsoft/finops-toolkit/blob/d9b73d4257834b255335e23d134ba8211f1f5e71/LICENSE) | Head `d9b73d4257834b255335e23d134ba8211f1f5e71`; MIT license file | Candidate FinOps reference; no file adopted. |
| `MicrosoftDocs/architecture-center`, `MicrosoftDocs/cloud-adoption-framework` | GitHub connector returned 404 for repository and `LICENSE` on 2026-12-20 | Location/license unresolved; no content adopted. Published Learn pages should be used for service claims. |

The three related implementation repositories in the plan have not been inspected or adopted. A source registry row for a future rule must include the exact source file and commit, license, applicability, inspection date and the specific guidance adopted before that rule is described as researched support.
