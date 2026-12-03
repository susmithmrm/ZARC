# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from trace_status_publication import project

REV = "a" * 40
IDS = [f"ZARC-FIX-{n:03}" for n in range(1, 7)]
CANONICAL = ("ID,Verification_ID\n" +
             "".join(f"{r},V-{r}\n" for r in IDS)).encode()
LEDGER = ("Requirement_ID,Verification_ID,Mapping_status,Evidence,Independent_review\n" +
          "".join(f"{r},V-{r},UNMAPPED,NOT RUN,OPEN\n" for r in IDS)).encode()
STATUSES = ("NOT_RUN", "BLOCKED", "FAILED", "PASSED", "RECORDED_ACCEPTED")


def fixture():
    return {"schema": 1, "source_commit": REV, "publication": "PUBLIC_METADATA_ONLY",
            "configurations": [{"id": "test-lab", "status": "SUPPORTED", "support_ref": "example-support"}],
            "results": [{"configuration": "test-lab", "requirement": req, "verification": "V-" + req,
                         "status": status, "evidence_sha256": None if i < 2 else "b" * 64,
                         "review_ref": "example-review" if i == 4 else None}
                        for i, (req, status) in enumerate(zip(IDS, STATUSES))]}


def render(f):
    return project(REV, CANONICAL, LEDGER, json.dumps(f).encode())


class PublicationTests(unittest.TestCase):
    def test_candidate_only_is_not_acceptance_or_support(self):
        report = project(REV, CANONICAL, LEDGER)
        self.assertEqual(report["publication_status"], "NO_CONFIGURATION_RECORDS")
        self.assertEqual(report["configurations"], [])
        self.assertEqual([r["requirement"] for r in report["trace"]], IDS)
        self.assertTrue(all(r["candidate_review"] == "OPEN" for r in report["trace"]))

    def test_exact_statuses_and_configuration_isolation(self):
        f = fixture()
        f["configurations"].append({"id": "alternate", "status": "UNASSESSED", "support_ref": None})
        report = render(f)
        alternate, primary = report["configurations"]
        self.assertEqual({r["status"] for r in alternate["results"]}, {"MISSING"})
        self.assertEqual([r["status"] for r in primary["results"]], [*STATUSES, "MISSING"])
        self.assertFalse(report["authorization_verified"])
        self.assertEqual(primary["results"][4]["review_ref"], "example-review")
        self.assertEqual(primary["results"][5]["evidence_sha256"], None)

    def test_acceptance_needs_scope_digest_review_and_support(self):
        for key, value in (("configuration", "other"), ("requirement", "other"),
                           ("verification", "V-other"), ("evidence_sha256", None),
                           ("review_ref", None)):
            f = fixture()
            f["results"][4][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                render(f)
        f = fixture()
        f["configurations"][0]["status"] = "UNSUPPORTED"
        with self.assertRaisesRegex(ValueError, "review or support"):
            render(f)

    def test_reject_stale_duplicate_and_undisclosed_metadata(self):
        f = fixture()
        ref = f["results"][0]
        for field, value in (("source_commit", "d" * 40), ("publication", "PRIVATE"),
                             ("results", [ref, copy.deepcopy(ref)]), ("notes", "not disclosed")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                render({**f, field: value})
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            project(REV, CANONICAL, LEDGER, b'{"schema":1,"schema":1}')

    def test_stale_trace_and_unsupported_ledger_are_not_coerced(self):
        with self.assertRaisesRegex(ValueError, "inventory mismatch"):
            project(REV, CANONICAL, LEDGER.rsplit(b"\n", 2)[0])
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            project(REV, CANONICAL, LEDGER.replace(b"V-ZARC-FIX-001", b"V-stale"))
        with self.assertRaisesRegex(ValueError, "unsupported candidate evidence"):
            project(REV, CANONICAL, LEDGER.replace(b"NOT RUN", b"ACCEPTED"))


if __name__ == "__main__":
    unittest.main()
