import hashlib
import re

from bidclarity.core.errors import DomainError
from bidclarity.schemas.models import Anchor, Document, Requirement

CLAUSE = re.compile(r"^\[([A-Z]+-\d+)\]\s+(.+)$")
VALUE = re.compile(r"\b([a-z_]+)=([^;\n]+)")


def extract(document: Document) -> list[Requirement]:
    raw = document.content.encode("utf-8")
    if len(raw) > 65536 or hashlib.sha256(raw).hexdigest() != document.content_hash:
        raise DomainError("Fixture document size or hash validation failed", 422)
    results = []
    for line_number, line in enumerate(document.content.splitlines(), start=1):
        match = CLAUSE.match(line)
        if match:
            results.append(
                Requirement(
                    id=match[1],
                    text=match[2],
                    domain="unclassified",
                    anchor=Anchor(
                        document_id=document.id,
                        document_version=document.version,
                        content_hash=document.content_hash,
                        line=line_number,
                        excerpt=line,
                    ),
                )
            )
    return results


def answers_for(requirement_id: str, documents: list[Document]) -> dict[str, str]:
    """Deterministic fixture grammar; NOT general document semantic interpretation."""
    result: dict[str, str] = {}
    for document in documents:
        for requirement in extract(document):
            if requirement.id == requirement_id:
                for key, value in VALUE.findall(requirement.text):
                    if key in result and result[key] != value.strip():
                        raise DomainError("Conflicting fixture clauses require authority review")
                    result[key] = value.strip()
    return result
