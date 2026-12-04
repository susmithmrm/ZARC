# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Produce a scoped, non-accepting review record for the public supplier fixtures."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess

from lab_recording import loads
from supplier_onboarding import check


ROOT = Path(__file__).resolve().parents[1]
CANONICAL = "docs/requirements-v2/Z12.csv"
FIXTURE = "lab/supplier-onboarding"
LINKS = {"ZARC-SUP-001": "T-SUP-001", "ZARC-SUP-018": "T-SUP-018", "ZARC-SUP-017": "T-SUP-017"}
QUALITY_INPUTS = ("IATF_CUSTOMER_SPECIFIC", "APQP_PPAP_OR_VDA_2", "FMEA", "8D", "FIELD_CHANGE")
SAMPLES = {
    "source": ("sample-source", "1.0.0", "COUNTS-OFFER", "synthetic-source-integration-owner"),
    "sink": ("sample-sink", "2.0.0", "COUNTS-ACCEPT", "synthetic-sink-integration-owner"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def requirement_links(raw):
    with io.StringIO(raw.decode("utf-8"), newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["ID"] in LINKS]
    if len(rows) != len(LINKS) or {r["ID"]: r["Verification_ID"] for r in rows} != LINKS:
        raise ValueError("canonical requirement identities drifted")
    return {r["ID"]: {"verification": r["Verification_ID"],
                       "requirement_and_acceptance_sha256": sha(json.dumps(
                           [r["Requirement"], r["Acceptance"]], separators=(",", ":")).encode())}
            for r in rows}


def package(case, submission, composition, notice, links):
    component, version, clause, accountable = SAMPLES[case]
    candidate = check(submission, composition, notice)
    if (candidate["component"], candidate["version"]) != (component, version):
        raise ValueError("fixture supplied to wrong customer review scope")
    return {
        "package": "public-synthetic-customer-" + case,
        "component": component,
        "version": version,
        "confidentiality": "PUBLIC_SYNTHETIC_ONLY",
        "scope": "metadata and declared composition only; no private application or contracted customer data",
        "controlled_record": {
            "clause": clause,
            "accountability_placeholder": accountable,
            "canonical_links": {key: links[key] for key in ("ZARC-SUP-001", "ZARC-SUP-018")},
            "acceptance_reviewer_role": "contractually authorized customer quality and product integration decision owner",
            "local_supporting_evidence": candidate,
            "customer_acceptance": "OPEN",
        },
        "contractual_quality_inputs": {
            key: {"state": "INPUT_OPEN", "required": "authorized contract clause and applicability/owner determination"}
            for key in QUALITY_INPUTS
        },
        "publication_of_real_package": "NOT_AUTHORIZED_BY_THIS_RECORD",
    }


def main():
    source = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, timeout=15).strip()
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=no"],
                               cwd=ROOT, text=True, timeout=15):
        raise ValueError("evidence requires a clean tracked checkout")
    paths = [CANONICAL, "LICENSE", f"{FIXTURE}/composition.json", *[f"{FIXTURE}/{case}-packet.json" for case in SAMPLES]]
    data = {path: (ROOT / path).read_bytes() for path in paths}
    links = requirement_links(data[CANONICAL])
    composition = loads(data[f"{FIXTURE}/composition.json"].decode("utf-8"))
    results = [package(case, loads(data[f"{FIXTURE}/{case}-packet.json"].decode("utf-8")),
                       composition, data["LICENSE"], links) for case in SAMPLES]
    print(json.dumps({"checkout": source, "input_sha256": {p: sha(raw) for p, raw in data.items()},
                      "trace_requirement": links["ZARC-SUP-017"], "packages": results,
                      "independent_review": "OPEN", "acceptance": "OPEN"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
