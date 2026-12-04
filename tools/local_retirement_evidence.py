# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Observe explicitly bounded local retirement of disposable fixture identities."""
from hashlib import sha256
import json
from pathlib import Path
import secrets
import subprocess
from tempfile import TemporaryDirectory

from lab_recording import loads, require

FILES = {"product_data": "observation.json", "credential": "fixture-token.bin", "binding": "active-binding.json"}
POLICY = {"scope": "DISPOSABLE_LOCAL_UNIT_RETIREMENT", "delete": sorted(FILES),
          "retain": ["digest_only_disposition", "local_revocation_tombstone"], "authority": "FIXTURE_ONLY"}


def raw(path):
    require(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= 8192, "plain scoped fixture file")
    return path.read_bytes()


def digest(data):
    return sha256(data).hexdigest()


def log(path, value):
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, sort_keys=True)
        f.write("\n")


def authorization(binding, presented, *, revoked):
    if revoked:
        return "REVOKED_LOCAL_FIXTURE"
    if binding is None:
        return "UNBOUND_LOCAL_FIXTURE"
    require(type(binding) is dict and binding.keys() == {"unit", "credential_sha256"}, "binding schema")
    return ("MATCH_LOCAL_FIXTURE" if secrets.compare_digest(digest(presented), binding["credential_sha256"])
            else "REFUSED_LOCAL_FIXTURE")


def access(root, presented):
    if (root / "revoked.json").is_file():
        return authorization(None, presented, revoked=True)
    file = root / FILES["binding"]
    binding = loads(raw(file).decode()) if file.is_file() else None
    return authorization(binding, presented, revoked=False)


def create(root, unit, temperature):
    root.mkdir()
    token = secrets.token_bytes(32)
    with (root / FILES["credential"]).open("xb") as f:
        f.write(token)
    log(root / FILES["binding"], {"unit": unit, "credential_sha256": digest(token)})
    log(root / FILES["product_data"], {"temperature_mc": temperature, "source": "synthetic-fixture"})
    return token


def inventory(root):
    require({p.name for p in root.iterdir()} == set(FILES.values()), "unclassified fixture files")
    return {name: digest(raw(root / filename)) for name, filename in FILES.items()}


def retire(root, unit, expected):
    actual = inventory(root)
    binding = loads(raw(root / FILES["binding"]).decode())
    require(actual == expected and binding.get("unit") == unit, "unit or scoped inventory mismatch")
    require(binding["credential_sha256"] == actual["credential"], "fixture credential binding mismatch")
    # Deny local lookup first. Even a retained in-memory copy cannot grant access.
    log(root / "revoked.json", {"unit": unit, "retired_binding_sha256": actual["binding"]})
    for filename in FILES.values():
        (root / filename).unlink()
    removed = {name: not (root / filename).exists() for name, filename in FILES.items()}
    require(all(removed.values()), "selected local files not all removed")
    log(root / "disposition.json", {"unit": unit, "policy": POLICY, "prior_file_sha256": actual,
                                   "selected_paths_absent": removed})
    require({p.name for p in root.iterdir()} == {"disposition.json", "revoked.json"}, "unexpected retained fixture file")
    return {"selected_paths_absent": removed, "disposition_sha256": digest(raw(root / "disposition.json")),
            "local_revocation_sha256": digest(raw(root / "revoked.json")),
            "prior_file_sha256": actual, "retained_kinds": sorted(POLICY["retain"])}


def main():
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    with TemporaryDirectory(prefix="zarc-local-retirement-") as work:
        root = Path(work)
        removed, survivor = root / "retiring", root / "separate"
        token = create(removed, "retire-one", 30000)
        survivor_token = create(survivor, "keep-one", 28000)
        actual, separate = inventory(removed), inventory(survivor)
        before = access(removed, token)
        require(before == "MATCH_LOCAL_FIXTURE", "fixture before state")
        try:
            retire(removed, "incorrect-unit", actual)
        except ValueError as err:
            require(str(err) == "unit or scoped inventory mismatch" and inventory(removed) == actual,
                    "mismatch did not refuse without changes")
        else:
            raise ValueError("mismatched unit accepted")
        outcome = retire(removed, "retire-one", actual)
        after = access(removed, token)
        other = access(survivor, survivor_token)
        require(after == "REVOKED_LOCAL_FIXTURE" and other == "MATCH_LOCAL_FIXTURE" and
                inventory(survivor) == separate, "local isolation or revocation failed")
    print(json.dumps({"schema": 1, "source_commit": revision, "scope": POLICY["scope"],
                      "before_access": before, "after_access_with_previous_token": after,
                      "separate_unit_access": other, "wrong_unit_refused_without_change": True,
                      "local_outcome": outcome, "hardware_secure_erase": "NOT RUN",
                      "external_revocation": "NOT RUN", "replacement_transfer": "NOT RUN",
                      "retention_policy_approval": "OPEN"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
