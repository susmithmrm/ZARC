# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Build the exact work-product index for one internal codec assessment handoff."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


BASELINE = "75729caec52c46465c659ab564c8e6358adc8d41"
PRODUCTS = {
    "WP-CROSSWALK": {
        "path": "docs/aspice-observation-codec-preparation.md",
        "purpose": "A04 scope and gap register",
        "blob": "7be73e56eed2aca8f6cfb3f3297541bd74ca6241"
    },
    "WP-CANON": {
        "path": "docs/requirements-v2/Z12.csv",
        "purpose": "Canonical CON-023, CON-031 and ADOPT-032",
        "blob": "5c3614ef7f8355349892fb29295d95868b8c9efa"
    },
    "WP-LEDGER": {
        "path": "requirements/CURRENT-IMPLEMENTATION.csv",
        "purpose": "Partial implementation trace, not acceptance",
        "blob": "c8becc2b3bc9836a5f84afdf68884473dc5a7d18"
    },
    "WP-A01-DECISIONS": {
        "path": "docs/codec-contract-consistency.md",
        "purpose": "A01 bounded fixture design obligations",
        "blob": "b86e6e8ff2d61be37f7dcf82bf6a7c92d743d661"
    },
    "WP-A01-IMPL": {
        "path": "src/observation_codec.c",
        "purpose": "Sample implementation",
        "blob": "707c837a561b92ed1e5b9b3294578134e9048870"
    },
    "WP-A01-API": {
        "path": "include/zarc/observation_codec.h",
        "purpose": "Public unit interface and preconditions",
        "blob": "a4f19ebb14ad9d1a8c45a5df37d09424f043dd29"
    },
    "WP-A01-HARNESS": {
        "path": "tests/codec_contract_trace.c",
        "purpose": "Named executable fixture cases",
        "blob": "058f29084def696f443774a8947c26d6d76f9d39"
    },
    "WP-A01-RUNNER": {
        "path": "tools/codec_contract_trace.py",
        "purpose": "Bidirectional trace compiler and result producer",
        "blob": "ffb8807b4c8ad40914fc8a9f92610d94b918b533"
    },
    "WP-A02-POLICY": {
        "path": "docs/codec-verification-selection.md",
        "purpose": "A02 selection, result and omission design",
        "blob": "97b99847cb9a8b75718ea0e2d544cb9729b9f3e0"
    },
    "WP-A02-RUNNER": {
        "path": "tools/codec_verification_selection.py",
        "purpose": "A02 executable selection and recording",
        "blob": "d4f21e934115bf3228416c5ed53d2ed5e996f647"
    },
    "WP-A02-TEST": {
        "path": "tests/test_codec_verification_selection.py",
        "purpose": "A02 result-state and selection cases",
        "blob": "17584ba2f78cc69338662986609611cf640f2a6d"
    },
    "WP-TOOLS": {
        "path": "docs/codec-tool-confidence.md",
        "purpose": "Tool context and open confidence questions",
        "blob": "fa645e505fb5e62ae89d4e35a7df85ec02a16328"
    }
}
HISTORICAL = {
    "CI-A01": {"run": "47152942864", "artifact": "15750034954",
               "checkout": "a0798ec0d029ac917812c4f93303f80c60cadff9",
               "snapshot": "separate historical bidirectional trace exercise"},
    "CI-A02": {"run": "47164489310", "artifact": "15756645854",
               "checkout": "84326a92d4fc1164434e532eefab5a5f5fe610ef",
               "snapshot": "separate historical codec-only selection, not expanded controller coverage"},
    "CI-TOOLS": {"run": "47129149028", "artifacts": ["15733764228", "15734778485"],
                 "checkout": "55444617e13cbed1b85b897ecc7b3b7fab06884c",
                 "snapshot": "separate historical GCC and Clang tool/cache/CTest records"},
}


def git_blob_id(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()


def verified_index(read_blob):
    checked = {}
    for item, planned in PRODUCTS.items():
        raw = read_blob(planned["path"])
        if not isinstance(raw, bytes) or git_blob_id(raw) != planned["blob"]:
            raise ValueError(f"{item}: exact baseline blob mismatch")
        checked[item] = {**planned, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    return {"schema": 1, "scope": "internal-host-observation-codec", "baseline": BASELINE,
            "work_products": checked, "historical_ci": HISTORICAL,
            "a03_independent_restoration": "OPEN", "a04_independent_assessment": "OPEN",
            "reviewer": None, "rating": None}


def read_committed(repo, path):
    return subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", f"{BASELINE}:{path}"], timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    args = parser.parse_args()
    try:
        index = verified_index(lambda path: read_committed(args.repo, path))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(2, f"handoff index refused: {error}\n")
    print(json.dumps(index, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
