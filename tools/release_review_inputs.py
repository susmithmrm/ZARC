# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local release-review readiness and dependency transition planning.

All declarations are unverified. This module cannot grant an acceptance verdict.
"""
from lab_recording import require
from scoped_evidence import token,hexid,canonical,sha

def review_readiness(change,evidence,reviewer):
    require(type(change) is dict and set(change)=={"id","revision","scope","author","origin","required_tests"},"change fields")
    require(all(token(change[k]) for k in ("id","scope","author")) and hexid(change["revision"],40)
            and change["origin"] in ("HUMAN","AI_ASSISTED"),"change identity")
    tests=change["required_tests"]
    require(type(tests) is list and 1<=len(tests)<=128 and all(token(t) for t in tests) and len(set(tests))==len(tests),"required tests")
    require(type(evidence) is list and len(evidence)<=128,"evidence inventory")
    by={}
    for e in evidence:
        require(type(e) is dict and set(e)=={"test","revision","scope","status","artifact_sha256"} and
                e["test"] in tests and e["test"] not in by,"evidence identity")
        require(e["revision"]==change["revision"] and e["scope"]==change["scope"] and
                e["status"] in ("PASS","FAIL","NOT_RUN"),"evidence scope")
        require((e["artifact_sha256"] is None if e["status"]=="NOT_RUN" else hexid(e["artifact_sha256"],64)),"evidence artifact identity")
        by[e["test"]]=e
    blockers=[t+": "+(by[t]["status"] if t in by else "MISSING") for t in sorted(tests) if t not in by or by[t]["status"]!="PASS"]
    require(type(reviewer) is dict and set(reviewer)=={"identity","kind","authority_ref","scope","conflicts"},"reviewer fields")
    require(token(reviewer["identity"]) and reviewer["kind"] in ("HUMAN","AUTOMATED") and
            token(reviewer["scope"]) and type(reviewer["conflicts"]) is bool and
            (reviewer["authority_ref"] is None or token(reviewer["authority_ref"])),"reviewer declaration")
    if reviewer["kind"]!="HUMAN":blockers.append("human reviewer required")
    if reviewer["identity"]==change["author"] or reviewer["conflicts"]:blockers.append("declared independence conflict")
    if reviewer["scope"]!=change["scope"] or reviewer["authority_ref"] is None:blockers.append("declared authority incomplete")
    return {"schema":1,"change_sha256":sha(canonical(change)),"evidence_sha256":sha(canonical(evidence)),
            "reviewer_declaration":dict(reviewer),"blockers":blockers,
            "status":"INCOMPLETE" if blockers else "READY_FOR_INDEPENDENT_REVIEW",
            "authority_verified":False,"acceptance":"OPEN","qualification_asserted":False}

def dependency_transition(inputs,configurations,dependency_id,alternatives):
    """Plan a transition; do not infer availability, license or compatibility."""
    require(type(inputs) is list and 1<=len(inputs)<=128,"input inventory")
    entries={}
    for x in inputs:
        require(type(x) is dict and set(x)=={"id","version","sha256","owner","availability","license_disposition"} and
                all(token(x[k]) for k in ("id","version","owner")) and hexid(x["sha256"],64) and x["id"] not in entries,"input identity")
        require(x["availability"] in ("AVAILABLE","END_OF_SUPPORT","UNAVAILABLE","UNKNOWN") and
                x["license_disposition"] in ("REVIEW_REQUIRED","DECLARED_ACCESSIBLE","RESTRICTED"),"input disposition")
        entries[x["id"]]=x
    require(dependency_id in entries and type(configurations) is list and 1<=len(configurations)<=64,"transition scope")
    affected=[];ids=set()
    for c in configurations:
        require(type(c) is dict and set(c)=={"id","inputs","verification_ids","maintenance_owner"} and
                token(c["id"]) and c["id"] not in ids and token(c["maintenance_owner"]),"configuration identity")
        ids.add(c["id"])
        require(type(c["inputs"]) is list and all(i in entries for i in c["inputs"]) and len(c["inputs"])==len(set(c["inputs"])),"configuration input identity")
        require(type(c["verification_ids"]) is list and 1<=len(c["verification_ids"])<=128 and
                all(token(v) for v in c["verification_ids"]) and len(c["verification_ids"])==len(set(c["verification_ids"])),"verification scope")
        if dependency_id in c["inputs"]:
            affected.append({"configuration":c["id"],"maintenance_owner":c["maintenance_owner"],
                             "required_reverification":sorted(c["verification_ids"])})
    require(type(alternatives) is list and len(alternatives)<=16,"alternatives")
    seen=set()
    for a in alternatives:
        require(type(a) is dict and set(a)=={"id","version","feasibility","owner"} and
                all(token(a[k]) for k in ("id","version","owner")) and
                a["feasibility"] in ("OPEN","REJECTED","REVIEW_REQUIRED") and (a["id"],a["version"]) not in seen,"alternative declaration")
        seen.add((a["id"],a["version"]))
    return {"schema":1,"dependency":dict(entries[dependency_id]),"input_inventory_sha256":sha(canonical(inputs)),
            "configuration_inventory_sha256":sha(canonical(configurations)),"affected":sorted(affected,key=lambda c:c["configuration"]),
            "alternatives":alternatives,"status":"TRANSITION_REVIEW_REQUIRED","customer_responsibility":"OPEN",
            "qualification_asserted":False,"acceptance":"OPEN",
            "limitations":"Declared inventories only; no reconstruction, legal approval or migration feasibility evidence."}
