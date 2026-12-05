# SPDX-License-Identifier: MIT
"""Check candidate clause review inventory; never grant acceptance."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/"docs/architecture/5.0.0"
def rows(path):
    with path.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
review=rows(A/"freeze-closure/clause-review.csv")
frozen=rows(ROOT/"docs/requirements/5.0.0/clauses.csv")
trace={r["Clause_ID"]:r for r in rows(A/"traceability/clause-traceability.csv")}
components={r["Component_ID"] for r in rows(A/"components.csv")}
interfaces={r["Interface_ID"] for r in rows(A/"interfaces.csv")}
assert len(review)==46 and len({r["Clause_ID"] for r in review})==46
assert {r["Clause_ID"] for r in review}=={r["Clause_ID"] for r in frozen}
for r in review:
    assert r["Inherited_Primary"]==trace[r["Clause_ID"]]["Component_ID"], r["Clause_ID"]
    assert set(r["Proposed_Support"].split(";"))<=components, r["Clause_ID"]
    assert set(r["Proposed_Interfaces"].split(";"))<=interfaces, r["Clause_ID"]
    assert r["Candidate_Finding"].strip() and r["Acceptance_Review_Focus"].strip()
    assert r["Review_Status"]=="AI_ASSISTED_CANDIDATE_REVIEW; OWNER_DISPOSITION_PENDING"
    assert r["Acceptance"]=="NOT RUN"
print("46/46 separate candidate clause review records; no independent approval or acceptance.")
