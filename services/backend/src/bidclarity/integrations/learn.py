"""Bounded public Microsoft Learn research. Never pass bid text to this adapter."""

import argparse
import asyncio
import hashlib
import json
import os
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Literal, Protocol, overload
from urllib.parse import urlsplit, urlunsplit
from uuid import uuid4

from jsonschema import SchemaError, ValidationError, validate
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import PaginatedRequestParams
from pydantic import BaseModel

from bidclarity.core.settings import ROOT, Settings
from bidclarity.integrations.fixtures import research_fixture
from bidclarity.schemas.models import Evidence

ENDPOINT = "https://learn.microsoft.com/api/mcp"
TOPICS = {
    "recovery-objectives": {
        "query": "Azure reliability disaster recovery requirements per workload RTO RPO",
        "preferred_path": "concept-business-continuity-high-availability-disaster-recovery",
        "excerpt": "Each component or flow in the workload might have individual RPO and RTO values.",
        "claim": "Recovery objectives can differ by workload component or flow.",
        "section": "Disaster recovery requirements",
    }
}


class Session(Protocol):
    @overload
    async def list_tools(self, cursor: str | None) -> Any: ...

    @overload
    async def list_tools(self, *, params: PaginatedRequestParams | None) -> Any: ...

    @overload
    async def list_tools(self) -> Any: ...

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> Any: ...


class ResearchResult(BaseModel):
    status: Literal["fixture", "source-validated", "partial", "unavailable"]
    evidence: Evidence | None = None
    reason: str | None = None
    tool_calls: int = 0
    source_hash: str | None = None
    cached: bool = False
    source_changed: bool = False


class CacheRecord(BaseModel):
    topic: str
    expires_at: datetime
    result: ResearchResult


class PublicGuidanceCache:
    """Local public-source cache. It stores no bid data and is not an approval store."""

    def __init__(self, directory: Path, ttl_seconds: int):
        self.directory = directory
        self.ttl_seconds = ttl_seconds

    def path(self, topic: str) -> Path:
        if topic not in TOPICS:
            raise ValueError("Unsupported public research topic")
        return self.directory / f"{topic}.json"

    def previous_hash(self, topic: str) -> str | None:
        """Read the last trusted public-source hash, including an expired record."""
        try:
            record = CacheRecord.model_validate_json(self.path(topic).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        result = record.result
        evidence = result.evidence
        config = TOPICS[topic]
        if (
            record.topic != topic
            or result.status != "source-validated"
            or evidence is None
            or not evidence.url
            or safe_url(evidence.url) != evidence.url
            or config["preferred_path"] not in evidence.url
            or evidence.excerpt != config["excerpt"]
            or evidence.claim != config["claim"]
            or not result.source_hash
            or evidence.source_hash != result.source_hash
            or not re.fullmatch(r"[0-9a-f]{64}", result.source_hash)
        ):
            return None
        return result.source_hash

    def load(self, topic: str, *, at: datetime | None = None) -> ResearchResult | None:
        at = at or datetime.now(UTC)
        try:
            record = CacheRecord.model_validate_json(self.path(topic).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        result = record.result
        evidence = result.evidence
        config = TOPICS[topic]
        if (
            self.ttl_seconds <= 0
            or record.topic != topic
            or record.expires_at.tzinfo is None
            or record.expires_at <= at
            or record.expires_at > at + timedelta(seconds=self.ttl_seconds)
            or result.status != "source-validated"
            or evidence is None
            or evidence.mode != "live-mcp"
            or evidence.review_status != "source-validated"
            or not evidence.url
            or safe_url(evidence.url or "") != evidence.url
            or config["preferred_path"] not in evidence.url
            or evidence.excerpt != config["excerpt"]
            or evidence.claim != config["claim"]
            or evidence.section != config["section"]
            or not result.source_hash
            or evidence.source_hash != result.source_hash
            or not re.fullmatch(r"[0-9a-f]{64}", result.source_hash)
        ):
            return None
        return result.model_copy(update={"cached": True, "tool_calls": 0})

    def save(self, topic: str, result: ResearchResult, *, at: datetime | None = None) -> None:
        if self.ttl_seconds <= 0 or result.status != "source-validated":
            return
        at = at or datetime.now(UTC)
        self.directory.mkdir(parents=True, exist_ok=True)
        target = self.path(topic)
        temporary = target.with_name(f"{target.name}.{uuid4().hex}.tmp")
        record = CacheRecord(
            topic=topic,
            expires_at=at + timedelta(seconds=self.ttl_seconds),
            result=result,
        )
        try:
            temporary.write_text(record.model_dump_json(), encoding="utf-8")
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)


def safe_url(raw: str) -> str | None:
    parts = urlsplit(raw)
    if (
        parts.scheme != "https"
        or parts.hostname != "learn.microsoft.com"
        or parts.username
        or parts.password
        or parts.port
        or not re.fullmatch(r"/(?:en-us/)?azure/[A-Za-z0-9_./-]+", parts.path)
    ):
        return None
    return urlunsplit(("https", "learn.microsoft.com", parts.path, "", ""))


def search_urls(result: Any) -> list[str]:
    candidates: list[str] = []
    structured = result.structuredContent
    if isinstance(structured, dict):
        for entry in structured.get("results", []):
            if isinstance(entry, dict):
                candidates.extend(str(entry.get(key, "")) for key in ("contentUrl", "url"))
    for block in result.content:
        if getattr(block, "type", None) == "text":
            candidates.extend(re.findall(r"https://learn\.microsoft\.com/[^\s\])>]+", block.text))
    return list(dict.fromkeys(url for raw in candidates if (url := safe_url(raw))))


async def discover(session: Session) -> tuple[Any, Any] | None:
    found = []
    cursor = None
    for _ in range(3):
        listing = await session.list_tools(
            params=PaginatedRequestParams(cursor=cursor) if cursor else None
        )
        found.extend(listing.tools)
        cursor = listing.nextCursor
        if not cursor:
            break
    search = next(
        (
            tool for tool in found
            if "docs" in tool.name.lower() and "search" in tool.name.lower()
            and "query" in tool.inputSchema.get("properties", {})
        ), None
    )
    fetch = next(
        (
            tool for tool in found
            if "docs" in tool.name.lower() and "fetch" in tool.name.lower()
            and "url" in tool.inputSchema.get("properties", {})
        ), None
    )
    return (search, fetch) if search and fetch else None


async def research_with_session(session: Session, topic: str) -> ResearchResult:
    config = TOPICS[topic]
    calls = 0
    for attempt in range(2):
        pair = await discover(session)
        if pair is None:
            return ResearchResult(status="unavailable", reason="Required Learn tools unavailable", tool_calls=calls)
        search, fetch = pair
        try:
            search_args = {"query": config["query"]}
            validate(search_args, search.inputSchema)
            response = await session.call_tool(search.name, search_args)
            calls += 1
            if response.isError:
                raise ValueError("Search tool returned an error")
            urls = search_urls(response)
            url = next((item for item in urls if config["preferred_path"] in item), None)
            if url is None:
                return ResearchResult(status="partial", reason="Expected public source not found in search", tool_calls=calls)
            fetch_args = {"url": url}
            validate(fetch_args, fetch.inputSchema)
            page = await session.call_tool(fetch.name, fetch_args)
            calls += 1
            if page.isError:
                raise ValueError("Fetch tool returned an error")
            markdown = "\n".join(
                block.text for block in page.content if getattr(block, "type", None) == "text"
            )
            if config["excerpt"] not in markdown or config["section"] not in markdown:
                return ResearchResult(status="partial", reason="Fetched page does not contain the checked excerpt and section", tool_calls=calls)
            title = markdown.splitlines()[0].removeprefix("# ").strip()
            source_hash = hashlib.sha256(markdown.encode()).hexdigest()
            return ResearchResult(
                status="source-validated",
                evidence=Evidence(
                    id="learn-recovery-live",
                    kind="microsoft-guidance",
                    mode="live-mcp",
                    url=url,
                    title=title,
                    retrieved_at=datetime.now(UTC).isoformat(),
                    section=config["section"],
                    excerpt=config["excerpt"],
                    claim=config["claim"],
                    review_status="source-validated",
                    source_hash=source_hash,
                ),
                tool_calls=calls,
                source_hash=source_hash,
            )
        except (ValueError, TypeError, SchemaError, ValidationError) as exc:
            # A stale tool contract gets one fresh discovery; errors never become evidence.
            if attempt:
                return ResearchResult(status="unavailable", reason=type(exc).__name__, tool_calls=calls)
    return ResearchResult(status="unavailable", reason="Tool contract changed", tool_calls=calls)


async def research(
    topic: str = "recovery-objectives",
    *,
    live: bool = False,
    refresh: bool = False,
    cache: PublicGuidanceCache | None = None,
) -> ResearchResult:
    if topic not in TOPICS:
        raise ValueError("Unsupported public research topic")
    if not live:
        return ResearchResult(status="fixture", evidence=research_fixture())
    cache = cache or PublicGuidanceCache(
        ROOT / ".local" / "learn-cache", Settings().learn_cache_ttl_seconds
    )
    if not refresh and (stored := cache.load(topic)) is not None:
        return stored
    try:
        async with asyncio.timeout(20):
            async with streamable_http_client(ENDPOINT) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await research_with_session(session, topic)
                    if result.status == "source-validated":
                        previous_hash = cache.previous_hash(topic)
                        result.source_changed = bool(
                            previous_hash and previous_hash != result.source_hash
                        )
                        cache.save(topic, result)
                    return result
    except Exception:
        # Do not leak transport details or public-search content into job/log output.
        return ResearchResult(status="unavailable", reason="Learn MCP connection failed")


def main() -> None:
    parser = argparse.ArgumentParser(description="Public Learn research smoke check")
    parser.add_argument("--live", action="store_true", help="Opt in to public Learn MCP network access")
    args = parser.parse_args()
    result = asyncio.run(research(live=args.live, refresh=args.live))
    print(json.dumps(result.model_dump(mode="json"), ensure_ascii=False))
    if args.live and result.status != "source-validated":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
