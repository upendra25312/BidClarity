import hashlib
import json

from bidclarity.core.settings import ROOT
from bidclarity.schemas.models import Document, Evidence

PACK = ROOT / "fixtures" / "synthetic" / "harbor"


def load_document(name: str) -> Document:
    if name not in {"rfp.md", "annexure.md", "amendment.md"}:
        raise ValueError("Only server-controlled fixture files are supported")
    data = (PACK / name).read_bytes()
    return Document(
        id=name,
        name=name,
        content=data.decode("utf-8"),
        content_hash=hashlib.sha256(data).hexdigest(),
        authority={
            "rfp.md": "base RFP",
            "annexure.md": "supplements NET-01",
            "amendment.md": "explicitly supersedes DR-01 only",
        }[name],
    )


def research_fixture() -> Evidence:
    return Evidence.model_validate_json(
        (ROOT / "fixtures/recordings/recovery-guidance.json").read_text()
    )


def rules() -> dict:
    return json.loads((ROOT / "rules/domains/resilience/first-slice.json").read_text())
