"""Policy checks before public MCP output can enter an opportunity."""

from datetime import UTC, datetime
from urllib.parse import urlsplit

from bidclarity.core.errors import DomainError
from bidclarity.core.settings import Settings
from bidclarity.integrations.learn import TOPICS, ResearchResult, safe_url
from bidclarity.schemas.models import Evidence


def validated_evidence(result: ResearchResult, settings: Settings) -> Evidence:
    evidence = result.evidence
    topic = TOPICS["recovery-objectives"]
    allowed_paths = {
        f"/azure/reliability/{topic['preferred_path']}",
        f"/en-us/azure/reliability/{topic['preferred_path']}",
    }
    if (
        result.status != "source-validated"
        or evidence is None
        or result.source_hash != evidence.source_hash
        or not evidence.url
        or safe_url(evidence.url) != evidence.url
        or urlsplit(evidence.url).path not in allowed_paths
        or evidence.section != topic["section"]
        or evidence.excerpt != topic["excerpt"]
        or evidence.claim != topic["claim"]
    ):
        raise DomainError("Public guidance source policy failed", 422)
    try:
        age = (datetime.now(UTC) - datetime.fromisoformat(evidence.retrieved_at)).total_seconds()
    except (TypeError, ValueError) as exc:
        raise DomainError("Public guidance retrieval time is invalid", 422) from exc
    if age < -60 or age > max(60, settings.learn_cache_ttl_seconds):
        raise DomainError("Public guidance is stale or future-dated", 422)
    return evidence
