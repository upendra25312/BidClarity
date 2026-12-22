# ADR-0002: bounded public research adapter

Accepted for the synthetic milestone, 2026-12-20.

Keep the opportunity pipeline in fixture mode by default. Put public Learn research behind an explicit adapter command using the locked MCP Python SDK and the documented Streamable HTTP endpoint. Discover the current search and fetch tools with `tools/list`, validate arguments against returned schemas, and fetch only a URL returned from search under `https://learn.microsoft.com/azure/`. A fixed topic registry prevents customer text, hostnames or bid excerpts from entering public queries.

The adapter returns fixture, source-validated, partial or unavailable states. A live source-validated result requires an exact excerpt and section on the fetched page; this confirms source fidelity for that claim, not technical applicability to a bid. The connection is bounded to 20 seconds, two discovery attempts and at most four search/fetch calls. Fixture runs perform no network calls. A live smoke test is opt-in and separate from CI and the application pipeline.

The adapter keeps public evidence under ignored `.local/learn-cache` with a configurable TTL (24 hours by default), canonical URL, exact excerpt and claim policy, and the fetched page hash. The smoke command forces a refresh; normal live adapter calls may reuse a fresh record. Expired or corrupt records are never returned as evidence. A changed page hash is flagged, but the adapter remains separate from opportunity analysis. Future wiring must record dependencies, stale affected approvals when guidance changes, and require specialist applicability review. Do not send private content to Learn MCP.
