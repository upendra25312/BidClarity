import asyncio
import json
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from bidclarity.integrations.learn import (
    PublicGuidanceCache,
    research,
    research_with_session,
    safe_url,
)

SOURCE = "https://learn.microsoft.com/azure/reliability/concept-business-continuity-high-availability-disaster-recovery"
EXCERPT = "Each component or flow in the workload might have individual RPO and RTO values."


def tool(name, field):
    return SimpleNamespace(
        name=name,
        inputSchema={"type": "object", "properties": {field: {"type": "string"}}, "required": [field]},
    )


class FakeSession:
    def __init__(self, url=SOURCE, page=f"# Recovery guide\n## Disaster recovery requirements\n{EXCERPT}"):
        self.url = url
        self.page = page
        self.calls = []
        self.listings = 0

    async def list_tools(self, *, params=None):
        self.listings += 1
        return SimpleNamespace(
            tools=[tool("microsoft_docs_search", "query"), tool("microsoft_docs_fetch", "url")],
            nextCursor=None,
        )

    async def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        if name == "microsoft_docs_search":
            return SimpleNamespace(
                structuredContent={"results": [{"contentUrl": self.url}]},
                content=[],
                isError=False,
            )
        return SimpleNamespace(
            structuredContent=None,
            content=[SimpleNamespace(type="text", text=self.page)],
            isError=False,
        )


def test_fixture_is_default_and_never_connects():
    result = asyncio.run(research())
    assert result.status == "fixture"
    assert result.tool_calls == 0
    assert result.evidence.review_status == "unverified-runtime"


def test_live_session_discovers_searches_then_fetches_public_page():
    session = FakeSession()
    result = asyncio.run(research_with_session(session, "recovery-objectives"))
    assert result.status == "source-validated"
    assert result.tool_calls == 2
    assert result.evidence.mode == "live-mcp"
    assert result.evidence.excerpt == EXCERPT
    assert session.listings == 1
    assert [name for name, _ in session.calls] == ["microsoft_docs_search", "microsoft_docs_fetch"]
    assert "Harbor" not in str(session.calls)


def test_external_or_internal_search_result_is_not_fetched():
    for url in ["http://127.0.0.1/private", "https://learn.microsoft.com.evil.test/azure/x"]:
        session = FakeSession(url=url)
        result = asyncio.run(research_with_session(session, "recovery-objectives"))
        assert result.status == "partial"
        assert result.tool_calls == 1
        assert len(session.calls) == 1
    assert safe_url("https://learn.microsoft.com@127.0.0.1/azure/reliability/x") is None


def test_missing_exact_excerpt_is_partial_not_validated():
    session = FakeSession(page="# Recovery guide\n## Disaster recovery requirements\nNo target statement")
    result = asyncio.run(research_with_session(session, "recovery-objectives"))
    assert result.status == "partial"
    assert result.evidence is None


def test_unknown_topic_rejected_before_network():
    try:
        asyncio.run(research("customer-rfp", live=True))
    except ValueError as exc:
        assert "Unsupported public research topic" in str(exc)
    else:
        raise AssertionError("Arbitrary research topic was accepted")


def test_public_cache_reuses_only_fresh_validated_source(tmp_path):
    at = datetime(2026, 12, 20, tzinfo=UTC)
    cache = PublicGuidanceCache(tmp_path, ttl_seconds=3600)
    validated = asyncio.run(research_with_session(FakeSession(), "recovery-objectives"))
    cache.save("recovery-objectives", validated, at=at)
    cached = cache.load("recovery-objectives", at=at + timedelta(minutes=30))
    assert cached is not None
    assert cached.cached and cached.tool_calls == 0
    assert cached.source_hash == validated.source_hash
    assert cache.load("recovery-objectives", at=at + timedelta(hours=2)) is None


def test_changed_or_corrupt_cached_source_is_not_reused(tmp_path):
    at = datetime(2026, 12, 20, tzinfo=UTC)
    cache = PublicGuidanceCache(tmp_path, ttl_seconds=3600)
    validated = asyncio.run(research_with_session(FakeSession(), "recovery-objectives"))
    cache.save("recovery-objectives", validated, at=at)
    path = cache.path("recovery-objectives")
    data = json.loads(path.read_text(encoding="utf-8"))
    data["result"]["evidence"]["url"] = "https://example.invalid/azure/fake"
    path.write_text(json.dumps(data), encoding="utf-8")
    assert cache.load("recovery-objectives", at=at + timedelta(minutes=1)) is None
    assert cache.previous_hash("recovery-objectives") is None
    path.write_text("{broken", encoding="utf-8")
    assert cache.load("recovery-objectives", at=at + timedelta(minutes=1)) is None


def test_page_hash_change_is_reported_on_refresh(tmp_path, monkeypatch):
    cache = PublicGuidanceCache(tmp_path, ttl_seconds=3600)
    original = asyncio.run(research_with_session(FakeSession(), "recovery-objectives"))
    cache.save("recovery-objectives", original)
    changed_page = f"# Recovery guide\n## Disaster recovery requirements\n{EXCERPT}\nUpdated note"

    class LiveSession(FakeSession):
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def initialize(self):
            return None

    @asynccontextmanager
    async def transport(_endpoint):
        yield None, None, None

    monkeypatch.setattr("bidclarity.integrations.learn.streamable_http_client", transport)
    monkeypatch.setattr(
        "bidclarity.integrations.learn.ClientSession",
        lambda *_args: LiveSession(page=changed_page),
    )
    changed = asyncio.run(research(live=True, refresh=True, cache=cache))
    assert changed.status == "source-validated"
    assert changed.source_changed
    assert changed.source_hash != original.source_hash
    assert cache.previous_hash("recovery-objectives") == changed.source_hash


def test_fixture_never_reads_live_cache(tmp_path):
    cache = PublicGuidanceCache(tmp_path, ttl_seconds=3600)
    validated = asyncio.run(research_with_session(FakeSession(), "recovery-objectives"))
    cache.save("recovery-objectives", validated)
    result = asyncio.run(research(cache=cache))
    assert result.status == "fixture"
    assert result.evidence.mode == "recorded-public-guidance"


def test_live_mode_uses_fresh_cache_and_never_returns_expired_evidence(tmp_path, monkeypatch):
    cache = PublicGuidanceCache(tmp_path, ttl_seconds=3600)
    validated = asyncio.run(research_with_session(FakeSession(), "recovery-objectives"))
    cache.save("recovery-objectives", validated)

    def blocked_connection(_endpoint):
        raise OSError("Network unavailable in this test")

    monkeypatch.setattr("bidclarity.integrations.learn.streamable_http_client", blocked_connection)
    fresh = asyncio.run(research(live=True, cache=cache))
    assert fresh.status == "source-validated" and fresh.cached
    assert fresh.tool_calls == 0

    expired = PublicGuidanceCache(tmp_path, ttl_seconds=0)
    unavailable = asyncio.run(research(live=True, cache=expired))
    assert unavailable.status == "unavailable"
    assert unavailable.evidence is None
