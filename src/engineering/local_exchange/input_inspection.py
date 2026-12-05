"""H0-01: read-only, offline inventory inspection and oracle comparison."""

from __future__ import annotations

from pathlib import Path

from .serialization import canonical_bytes, load_json
from .model import compare_snapshots, load_workspace, take_snapshot
from .offline import network_blocked
from .validate import validate_workspace

_FACT_FIELDS = (
    "fact_id",
    "subject_id",
    "attribute",
    "value",
    "unit",
    "value_type",
    "authority",
    "authority_kind",
    "derived_from",
    "revision",
    "sensitivity",
    "optional_status",
    "note",
)


def normalize_fact(fact: dict) -> dict:
    return {key: fact[key] for key in _FACT_FIELDS if key in fact}


def _normalized_files(workspace) -> list[dict]:
    files = [
        {
            "path": item.path,
            "role": item.role,
            "schema": item.schema,
            "sha256": item.actual_sha256,
        }
        for item in workspace.files
    ]
    return sorted(files, key=lambda item: item["path"])


def _normalized_revisions(workspace) -> dict[str, list[dict]]:
    revisions: dict[str, list[dict]] = {}
    for revision in workspace.manifest.get("revisions", []):
        revisions[revision] = sorted(
            (normalize_fact(fact) for fact in workspace.facts_by_revision(revision)),
            key=lambda fact: fact["fact_id"],
        )
    return revisions


def inventory_view(workspace) -> dict:
    return {
        "workspace_id": workspace.workspace_id,
        "configuration_id": workspace.configuration_id,
        "active_revision": workspace.manifest.get("active_revision"),
        "files": _normalized_files(workspace),
        "revisions": _normalized_revisions(workspace),
    }


def compare_to_oracle(actual: dict, expected: dict) -> list[str]:
    differences: list[str] = []
    for key in ("workspace_id", "configuration_id", "active_revision"):
        if actual.get(key) != expected.get(key):
            differences.append(f"{key}: expected {expected.get(key)!r}, got {actual.get(key)!r}")

    expected_files = sorted(expected.get("files", []), key=lambda item: item.get("path", ""))
    actual_files = sorted(actual.get("files", []), key=lambda item: item.get("path", ""))
    if canonical_bytes(expected_files) != canonical_bytes(actual_files):
        expected_map = {item.get("path"): item for item in expected_files}
        actual_map = {item.get("path"): item for item in actual_files}
        for path in sorted(set(expected_map) | set(actual_map)):
            if expected_map.get(path) != actual_map.get(path):
                differences.append(f"file {path}: digest or metadata differs")

    expected_revisions = expected.get("revisions", {})
    actual_revisions = actual.get("revisions", {})
    for revision in sorted(set(expected_revisions) | set(actual_revisions)):
        expected_facts = sorted(
            expected_revisions.get(revision, []), key=lambda fact: fact.get("fact_id", "")
        )
        actual_facts = sorted(
            actual_revisions.get(revision, []), key=lambda fact: fact.get("fact_id", "")
        )
        if canonical_bytes(expected_facts) != canonical_bytes(actual_facts):
            expected_map = {item.get("fact_id"): item for item in expected_facts}
            actual_map = {item.get("fact_id"): item for item in actual_facts}
            for fact_id in sorted(set(expected_map) | set(actual_map)):
                if expected_map.get(fact_id) != actual_map.get(fact_id):
                    differences.append(f"{revision}/{fact_id}: expected fact differs")
    return differences


def inspect_workspace(
    root: Path,
    expected_inventory: Path | None = None,
    offline: bool = True,
) -> dict:
    root = Path(root).resolve()
    before = take_snapshot(root)
    if offline:
        with network_blocked() as network:
            workspace = load_workspace(root)
            validation = validate_workspace(workspace)
            network_attempts = network["network_attempts"]
    else:
        workspace = load_workspace(root)
        validation = validate_workspace(workspace)
        network_attempts = 0
    after = take_snapshot(root)
    snapshot_differences = compare_snapshots(before, after)
    source_unchanged = not snapshot_differences
    result = {
        "case_id": "H0-01",
        "workspace_id": workspace.workspace_id,
        "configuration_id": workspace.configuration_id,
        "offline": offline,
        "network_attempts": network_attempts,
        "workspace_read_only": all(item["read_only"] for item in before.values()) if before else False,
        "source_unchanged": source_unchanged,
        "snapshot_differences": snapshot_differences,
        "file_count": len(before),
        "validation": validation.to_dict(),
        "schema_registry": [
            {"schema_id": schema_id, "sha256": digest}
            for schema_id, digest in sorted(workspace.schema_digests.items())
        ],
    }
    if validation.verdict != "PASS":
        result.update({"verdict": "FAIL", "oracle_match": False, "oracle_differences": ["validation failed"]})
        return result

    actual = inventory_view(workspace)
    result["inventory"] = actual
    if expected_inventory is None:
        result.update({"verdict": "PASS", "oracle_match": None, "oracle_differences": []})
        return result
    expected = load_json(Path(expected_inventory))
    differences = compare_to_oracle(actual, expected)
    oracle_match = not differences
    verdict = "PASS" if oracle_match and source_unchanged and network_attempts == 0 else "FAIL"
    result.update(
        {
            "verdict": verdict,
            "oracle_match": oracle_match,
            "oracle_differences": differences,
        }
    )
    return result
