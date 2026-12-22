"""Validate synthetic draft labels and their provisional content hashes.

This checks structure and traceability only. It computes no quality metric.
"""

import argparse
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
DATASETS = ROOT / "evals" / "datasets"
SCHEMA = ROOT / "contracts" / "evaluation-pack.schema.json"
MANIFEST = DATASETS / "manifest.json"
CONTAMINATION = ROOT / "evals" / "contamination.json"
SPLITS = ("development", "held-out")


def content_hash(path: Path) -> str:
    """Normalize text line endings so the manifest is stable across platforms."""
    content = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def source_line(directory: Path, anchor: dict, clause: str | None = None) -> str:
    name = anchor["document"]
    path = directory / name
    if not path.is_file() or path.parent != directory:
        raise ValueError(f"Missing source document: {directory.name}/{name}")
    lines = path.read_text(encoding="utf-8").splitlines()
    line_number = anchor["line"]
    if line_number > len(lines):
        raise ValueError(f"Source line out of range: {directory.name}/{name}:{line_number}")
    text = lines[line_number - 1]
    if clause and not text.startswith(f"{clause} | ") and not text.startswith(f"{clause},"):
        raise ValueError(f"Clause anchor mismatch: {directory.name}/{name}:{line_number}")
    return text


def validate_pack(directory: Path, validator: Draft202012Validator) -> tuple[dict, dict]:
    label_path = directory / "labels.json"
    labels = json.loads(label_path.read_text(encoding="utf-8"))
    errors = sorted(validator.iter_errors(labels), key=lambda item: str(item.path))
    if errors:
        raise ValueError(f"{directory.name}/labels.json: {errors[0].message}")
    if labels["pack_id"] != directory.name or labels["split"] != directory.parent.name:
        raise ValueError(f"Pack identity mismatch: {directory}")
    gap_ids: set[str] = set()
    for gap in labels["material_gaps"]:
        if gap["id"] in gap_ids:
            raise ValueError(f"Duplicate gap ID: {gap['id']}")
        gap_ids.add(gap["id"])
        source_line(directory, gap["source"], gap["clause"])
        if "supersedes" in gap:
            source_line(directory, gap["supersedes"], gap["clause"])
            if gap["source"]["document"] != "amendment.md":
                raise ValueError(f"Superseded gap must cite amendment: {gap['id']}")
    for answered in labels["answered_cases"]:
        source_line(directory, answered["requirement_source"], answered["clause"])
        source_line(directory, answered["answer_source"], answered["clause"])
    for group in ("irrelevant_checks", "deferred_details"):
        for item in labels[group]:
            source_line(directory, item["source"])
    case_ids: set[str] = set()
    for case in labels["answer_closure_cases"]:
        if case["id"] in case_ids or case["gap_id"] not in gap_ids:
            raise ValueError(f"Invalid answer case reference: {case['id']}")
        case_ids.add(case["id"])
        if (case["expected_state"] == "answered") == bool(case["remaining_decisions"]):
            raise ValueError(f"Answer case remaining decisions do not match state: {case['id']}")
    files = sorted(
        path for path in directory.iterdir()
        if path.is_file() and path.suffix in {".md", ".csv", ".json"}
    )
    if label_path not in files or len(files) < 3:
        raise ValueError(f"Pack needs labels and at least two documents: {directory.name}")
    for gap in labels["material_gaps"]:
        if gap["owner_review_status"] == "agreed" and not labels["independent_review"]:
            raise ValueError(f"Owner agreement needs independent review: {gap['id']}")
    entry = {
        "id": labels["pack_id"],
        "split": labels["split"],
        "files": {path.name: content_hash(path) for path in files},
    }
    return labels, entry


def check(*, write_manifest: bool = False) -> dict:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    contamination = json.loads(CONTAMINATION.read_text(encoding="utf-8"))
    if contamination["independent_or_blind_claim"] or not contamination["agent_can_access_all_labels"]:
        raise ValueError("Contamination record overstates independence")
    entries: list[dict] = []
    labels_by_split: dict[str, list[dict]] = {split: [] for split in SPLITS}
    for split in SPLITS:
        directories = sorted(path for path in (DATASETS / split).iterdir() if path.is_dir())
        if len(directories) != 3:
            raise ValueError(f"Expected three {split} packs; found {len(directories)}")
        for directory in directories:
            labels, entry = validate_pack(directory, validator)
            labels_by_split[split].append(labels)
            entries.append(entry)
    all_labels = labels_by_split["development"] + labels_by_split["held-out"]
    counts = {
        "packs": len(all_labels),
        "development_gaps": sum(len(item["material_gaps"]) for item in labels_by_split["development"]),
        "held_out_gaps": sum(len(item["material_gaps"]) for item in labels_by_split["held-out"]),
        "answer_closure_cases": sum(len(item["answer_closure_cases"]) for item in all_labels),
        "answered_cases": sum(len(item["answered_cases"]) for item in all_labels),
        "irrelevant_checks": sum(len(item["irrelevant_checks"]) for item in all_labels),
        "deferred_details": sum(len(item["deferred_details"]) for item in all_labels),
        "critical_gaps": sum(
            gap["critical"] for item in all_labels for gap in item["material_gaps"]
        ),
        "owner_candidates": sum(len(item["material_gaps"]) for item in all_labels),
        "agreed_owner_cases": sum(
            gap["owner_review_status"] == "agreed"
            for item in all_labels for gap in item["material_gaps"]
        ),
        "human_reviewed_packs": sum(item["independent_review"] for item in all_labels),
    }
    domains = {gap["domain"] for item in all_labels for gap in item["material_gaps"]}
    if (
        counts["development_gaps"] < 15
        or counts["held_out_gaps"] < 15
        or counts["answer_closure_cases"] < 10
        or counts["owner_candidates"] < 10
        or domains != {"platform", "networking", "applications", "data-ai", "operations"}
        or not any(name.endswith(".csv") for entry in entries for name in entry["files"])
        or sum("amendment.md" in entry["files"] for entry in entries) < 2
    ):
        raise ValueError("Dataset does not meet draft size or scenario coverage")
    manifest = {
        "version": 1,
        "status": "provisional-agent-draft-not-independent",
        "packs": entries,
    }
    if write_manifest:
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    elif json.loads(MANIFEST.read_text(encoding="utf-8")) != manifest:
        raise ValueError("Draft manifest differs from source files; inspect changes before refreshing hashes")
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate draft synthetic evaluation packs")
    parser.add_argument("--write-manifest", action="store_true")
    args = parser.parse_args()
    counts = check(write_manifest=args.write_manifest)
    print(json.dumps({"dataset": "agent-draft-unreviewed", "semantic_score": None, **counts}))


if __name__ == "__main__":
    main()
