# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
"""Verify the 5.0.0 requirements snapshot and its rendered publications."""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIR = Path("docs/requirements/5.0.0")
BASELINE = "requirements-v5.0.0-terminology-draft.1"
LEGACY_COMMITS = {
    "requirements-v1.0.0": "f0ba658a7eab25bd46f705deddf9e4dcb538dbbd",
    "requirements-v1.1.0": "c0bd2c392af986df052a8f0bfbf2a965702c7801",
}
OLD_REGISTER = "docs/architecture/12-Requirements-Verification.csv"
REQ_ID = r"ZARC-[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-[0-9]+"
CLAUSE_ID = rf"{REQ_ID}\.[1-9][0-9]*"
NAMESPACE = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
COLUMNS = {
    "requirements.csv": ("ID", "Parent", "Scope", "Gate", "Owner", "Profile",
                         "Applicability", "Claim_scope", "Requirement", "Acceptance",
                         "Verification_method", "Stakeholder_needs", "Status", "Evidence"),
    "clauses.csv": ("Clause_ID", "Parent_ID", "Scope", "Requirement", "Acceptance"),
    "needs.csv": ("ID", "Need"),
    "vocabulary.csv": ("Condition", "Meaning", "Kind"),
    "trace.csv": ("Requirement_ID", "Verification_ID", "Method", "Evidence"),
    "mapping-1.0.0-to-5.0.0.csv": (
        "Old_ID", "Primary_ID", "Successor_IDs", "Disposition",
        "Statement", "Acceptance", "Review", "Rationale",
    ),
}
ARTIFACTS = {"software-requirements.docx", "software-requirements.pdf"}
FILES = {*COLUMNS, *ARTIFACTS, "README.md"}
SCOPE = "Requirements-only terminology revision; product acceptance NOT RUN."
COUNTS = {
    "requirements": 380, "clauses": 46, "needs": 54,
    "activation_conditions": 111, "scope_qualifiers": 20, "trace_rows": 380,
    "historical_mapping_rows": 267,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def record_index(rows, key, label):
    result = {row[key]: row for row in rows}
    require(len(rows) == len(result), f"{label}: duplicate {key}")
    return result


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == COLUMNS[path.name], f"{path.name}: header mismatch")
        rows = list(reader)
    require(rows and all(None not in row and all(v and v.strip() == v for v in row.values())
                         for row in rows), f"{path.name}: missing, empty, or padded fields")
    return rows


def paragraph_text(element):
    return "".join(node.text or "" for node in element.findall(".//w:t", NAMESPACE))


def publication(path):
    """Read the SRS's native Word headings, labelled fields and data tables."""
    with ZipFile(path) as archive:
        document = ET.fromstring(archive.read("word/document.xml"))
    tables = {}
    requirements, clauses = [], []
    current = None
    clause = None
    for element in document.find("w:body", NAMESPACE):
        if element.tag.endswith("}tbl"):
            rows = [[paragraph_text(cell) for cell in row.findall("w:tc", NAMESPACE)]
                    for row in element.findall("w:tr", NAMESPACE)]
            if rows[0] == ["Need", "Engineering problem to address"]:
                require("needs" not in tables, "duplicate needs table")
                tables["needs"] = [{"ID": key, "Need": value} for key, value in rows[1:]]
            if rows[0] == ["Term", "Meaning"] and any(key.startswith("SELECTED:") for key, _ in rows[1:]):
                require("vocabulary" not in tables, "duplicate vocabulary table")
                tables["vocabulary"] = [
                    {"Condition": key, "Meaning": value,
                     "Kind": "activation" if key.startswith("SELECTED:") else "qualifier"}
                    for key, value in rows[1:]
                ]
            continue
        if not element.tag.endswith("}p"):
            continue
        text = paragraph_text(element)
        style = element.find("w:pPr/w:pStyle", NAMESPACE)
        style_name = style.get(f"{{{NAMESPACE['w']}}}val") if style is not None else ""
        if style_name.startswith("Heading"):
            current = None
            if style_name == "Heading3" and re.fullmatch(REQ_ID, text):
                current = {"ID": text}
                requirements.append(current)
            continue
        if current is None or "  " not in text:
            continue
        label, value = text.split("  ", 1)
        if label == "Allocation":
            scope, gate, owner, profile = value.split(" · ", 3)
            current.update(Scope=scope, Gate=gate, Owner=owner, Profile=profile)
        elif label == "Applicability":
            applicability, _, claim = value.removesuffix(".").partition(". Claim scope: ")
            current.update(Applicability=applicability, Claim_scope=claim)
        elif label in {"Requirement", "Acceptance"}:
            require(label not in current, f"{current['ID']}: duplicate {label} in publication")
            current[label] = value
        elif label == "Verification":
            current["Verification_method"] = value
        elif label == "Stakeholder need":
            needs = value.split(" · ")
            current.update(Parent=needs[0], Stakeholder_needs=";".join(needs))
        elif re.fullmatch(rf"{CLAUSE_ID} · .+", label):
            identifier, scope = label.split(" · ", 1)
            clause = dict(Clause_ID=identifier, Parent_ID=current["ID"],
                          Scope=scope, Requirement=value)
            clauses.append(clause)
        elif label == "Clause acceptance":
            require(clause and clause["Parent_ID"] == current["ID"] and
                    "Acceptance" not in clause, f"{current['ID']}: orphan clause acceptance")
            clause["Acceptance"] = value
    return requirements, clauses, tables["needs"], tables["vocabulary"], paragraph_text(document)


def validate_approval(payload, manifest, directory, allowed_signers, require_approved):
    approval = json.loads((directory / "approval.json").read_bytes())
    require(set(approval) == {"decision", "signature"}, "approval fields")
    decision = approval["decision"]
    expected = {
        "baseline": BASELINE,
        "change_request": manifest["change_request"],
        "approval_scope": SCOPE,
        "manifest_sha256": sha256(payload),
        "artifact_sha256": manifest["artifact_sha256"],
        "acceptance_evidence": "NOT RUN",
    }
    require(all(decision.get(k) == v for k, v in expected.items()), "approval/hash binding")
    require(set(decision) == {*expected, "status", "signer", "approved_at", "selected_scope"},
            "approval decision fields")
    if decision["status"] == "PENDING":
        require(not require_approved, "signed requirements approval is pending")
        require(approval["signature"] is None and all(decision[k] is None for k in
                ("signer", "approved_at", "selected_scope")), "pending approval claims assent")
        return "PENDING"
    require(decision["status"] == "APPROVED" and allowed_signers is not None,
            "approval requires an independently maintained allowed-signers file")
    require(isinstance(decision["approved_at"], str) and
            re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", decision["approved_at"]),
            "approval timestamp must be UTC")
    require(isinstance(decision["selected_scope"], str) and decision["selected_scope"].strip(),
            "approved scope is required")
    require(isinstance(decision["signer"], str) and re.fullmatch(r"[A-Za-z0-9@._-]+", decision["signer"]),
            "invalid approval signer")
    require(isinstance(approval["signature"], str) and approval["signature"].startswith("-----BEGIN SSH SIGNATURE-----"),
            "missing SSH signature")
    signed = json.dumps(decision, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    with tempfile.TemporaryDirectory() as temp:
        signature = Path(temp) / "decision.sig"
        signature.write_text(approval["signature"], encoding="utf-8")
        check = subprocess.run(
            ["ssh-keygen", "-Y", "verify", "-f", str(allowed_signers),
             "-I", decision["signer"], "-n", "zarc-requirements-approval", "-s", str(signature)],
            input=signed, capture_output=True,
        )
        require(check.returncode == 0, "approval signature or signer is invalid")
    return "APPROVED"


def validate(allowed_signers=None, require_approved=False):
    directory = ROOT / DIR
    require({p.name for p in directory.iterdir()} == FILES | {"manifest.json", "approval.json"},
            "snapshot files differ from controlled inventory")
    for tag, commit in LEGACY_COMMITS.items():
        require(git("rev-parse", f"{tag}^{{commit}}").decode().strip() == commit,
                f"{tag}: immutable tag target changed")
    old = list(csv.DictReader(io.StringIO(git("show", f"{LEGACY_COMMITS['requirements-v1.0.0']}:{OLD_REGISTER}").decode())))
    old_ids = record_index(old, "ID", "v1.0.0")
    manifest_bytes = (directory / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    require(manifest["schema"] == 2 and manifest["baseline"] == BASELINE and
            manifest["canonical_register"] == (DIR / "requirements.csv").as_posix() and
            manifest["approval_scope"] == SCOPE and manifest["counts"] == COUNTS and
            manifest["historical_baselines"] == LEGACY_COMMITS and
            manifest["change_request"] == "https://github.com/zarc-labs/ZARC/issues/345",
            "manifest identity, scope, provenance or counts")
    actual_blobs = {(DIR / name).as_posix(): git_blob((directory / name).read_bytes())
                    for name in sorted(FILES)}
    require(manifest["controlled_file_git_blobs"] == actual_blobs, "controlled Git blob mismatch")
    require(manifest["artifact_sha256"] == {name: sha256((directory / name).read_bytes())
                                            for name in ARTIFACTS}, "artifact SHA-256 mismatch")

    req, clauses, needs, vocab, trace, mapping = [
        read_csv(directory / name) for name in COLUMNS
    ]
    actual = dict(requirements=len(req), clauses=len(clauses), needs=len(needs),
                  activation_conditions=sum(row["Kind"] == "activation" for row in vocab),
                  scope_qualifiers=sum(row["Kind"] == "qualifier" for row in vocab),
                  trace_rows=len(trace), historical_mapping_rows=len(mapping))
    require(actual == COUNTS and len(vocab) == 131, "record count mismatch")
    req_ids = record_index(req, "ID", "requirements")
    need_ids = record_index(needs, "ID", "needs")
    vocabulary = record_index(vocab, "Condition", "vocabulary")
    clauses_by_id = record_index(clauses, "Clause_ID", "clauses")
    require(set(need_ids) == {f"N{i:02}" for i in range(1, 55)}, "need IDs must be N01–N54")
    require(all((row["Kind"] == "activation") == row["Condition"].startswith("SELECTED:")
                for row in vocab), "vocabulary kind")
    approval_status = json.loads((directory / "approval.json").read_bytes())["decision"]["status"]
    for row in req:
        identifier = row["ID"]
        links = row["Stakeholder_needs"].split(";")
        require(re.fullmatch(REQ_ID, identifier) and row["Parent"] == links[0] and
                set(links) <= need_ids.keys() and len(links) == len(set(links)), f"{identifier}: ID or needs")
        require(set(row["Applicability"].split(" / ")) <= vocabulary.keys(),
                f"{identifier}: unknown applicability condition")
        require(row["Status"] == ("DRAFT" if approval_status == "PENDING" else "BASELINED") and row["Evidence"] == "NOT RUN" and
                "shall" in row["Requirement"].casefold(), f"{identifier}: baseline or normative field")
    for row in clauses:
        identifier = row["Clause_ID"]
        require(re.fullmatch(CLAUSE_ID, identifier) and identifier.rsplit(".", 1)[0] == row["Parent_ID"]
                and row["Parent_ID"] in req_ids, f"{identifier}: clause parent or ID")
    trace_by_req = record_index(trace, "Requirement_ID", "trace")
    record_index(trace, "Verification_ID", "trace")
    require(trace_by_req.keys() == req_ids.keys(), "trace must cover exactly the register")
    for key, row in trace_by_req.items():
        require(row == dict(Requirement_ID=key, Verification_ID=f"V-{key}",
                            Method=req_ids[key]["Verification_method"], Evidence="NOT RUN"),
                f"{key}: verification method, ID or evidence drift")
    require(record_index(mapping, "Old_ID", "mapping").keys() == old_ids.keys(), "historical mapping coverage")
    for row in mapping:
        key = row["Old_ID"]
        primary = row["Primary_ID"]
        successors = row["Successor_IDs"].split(";")
        require(successors[0] == primary and set(successors) <= req_ids.keys() and
                len(successors) == len(set(successors)), f"{key}: invalid successor")
        require((primary == key) == (key in req_ids) and
                (row["Disposition"] == "CONSOLIDATED") == (key != primary),
                f"{key}: invalid mapping disposition")
        for field in ("Statement", "Acceptance"):
            source_field = "Requirement" if field == "Statement" else field
            comparison = "IDENTICAL" if old_ids[key][source_field] == req_ids[primary][source_field] else "REVISED"
            require(row[field] == comparison, f"{key}: stale {field.lower()} comparison")

    doc_req, doc_clauses, doc_needs, doc_vocab, full_text = publication(directory / "software-requirements.docx")
    compare_fields = set(COLUMNS["requirements.csv"]) - {"Status", "Evidence"}
    require(doc_req == [{k: row[k] for k in compare_fields} for row in req],
            "DOCX requirement text or metadata differs from canonical register")
    require((doc_clauses, doc_needs, doc_vocab) == (clauses, needs, vocab),
            "DOCX clauses, needs or vocabulary differ from canonical data")
    references = set(re.findall(rf"\b(?:{CLAUSE_ID}|{REQ_ID})\b", full_text))
    require(not references - req_ids.keys() - clauses_by_id.keys() - {"ZARC-SRS-5"},
            f"publication references unknown or legacy IDs: {references - req_ids.keys() - clauses_by_id.keys() - {'ZARC-SRS-5'}}")
    status = validate_approval(manifest_bytes, manifest, directory, allowed_signers, require_approved)
    print(f"PASS: {len(req)} requirements, {len(clauses)} clauses, {len(mapping)} historical dispositions; "
          f"DOCX rendering and artifact hashes match. Approval: {status}; acceptance: NOT RUN.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-approved", action="store_true")
    parser.add_argument("--allowed-signers", type=Path)
    args = parser.parse_args()
    signers = args.allowed_signers
    try:
        # Protected CI variables provide a trust root without putting signing keys in the snapshot.
        env_signers = os.environ.get("ZARC_REQUIREMENTS_ALLOWED_SIGNERS")
        with tempfile.TemporaryDirectory() as tmp:
            if signers is None and env_signers:
                signers = Path(tmp) / "allowed_signers"
                signers.write_text(env_signers + "\n", encoding="utf-8")
            if signers is None:
                repository_signers = ROOT / ".github/allowed-signers" / BASELINE
                if repository_signers.is_file():
                    signers = repository_signers
            validate(signers, args.require_approved)
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"requirements 5.0.0: {error}\n")


if __name__ == "__main__":
    main()
