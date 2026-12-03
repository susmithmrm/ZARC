# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Candidate applicability evaluation; never authorizes a deployment or excludes a requirement.

Rules are a deliberately limited interpretation of the current open scope dictionary.
Unallocated or ambiguous predicates remain unresolved; no requirement-specific switches.
"""
import argparse
import csv
import json
from pathlib import Path
from collections import Counter
from lab_recording import require,loads
from scoped_evidence import canonical,sha
ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"docs/requirements-v2"
PROFILES=("standalone","distributed","zonal","companion","integrated")
DERIVED={"AI","EDGE_AI_OR_EXTERNAL_AI","ZONE"}
# Only explicit unconditional implications from the scope dictionary.
IMPLIES={
    "AUTOMOTIVE_DIAGNOSTICS":("DIAGNOSTICS",),
    "BROKER":("HOST","TRANSPORT"),
    "CAN_DIAGNOSTICS":("CAN","AUTOMOTIVE_DIAGNOSTICS","TRANSPORT"),
    "COMMERCIAL_PILOT":("INDUSTRY_PILOT",),
    "COORDINATED_UPDATE":("UPDATE",),
    "DOIP":("AUTOMOTIVE_DIAGNOSTICS","ETHERNET","TRANSPORT"),
    "FLEET":("HOST","TRANSPORT"),
    "MANUFACTURING":("SOFTWARE_INVENTORY",),
    "MIXED_CRITICALITY":("ISOLATION","SAFETY_SCOPE"),
    "MULTI_APP":("COMPONENTS",),
    "RELOCATABLE_COMPONENTS":("COMPONENTS",),
    "RUNTIME_RELOCATION":("RELOCATABLE_COMPONENTS",),
    "SAFETY_COMMUNICATION":("SAFETY_SCOPE","TRANSPORT"),
    "SDV":("HOST",),"SOC_IPC":("TRANSPORT",),
    "SOME_IP_HOST":("SOME_IP","HOST"),"SOVD":("DIAGNOSTICS",),
    "SYSTEM_SLEEP":("PM",),"T1S":("ETHERNET",),
    "TSN":("ETHERNET",),"UPDATE":("SOFTWARE_INVENTORY",),"VHAL":("HOST",),
    "AI_SAFETY":("SAFETY_SCOPE",)
}
# Conditions involving additional allocations are not inferred from a feature name.
CONDITIONAL={"CALIBRATION","CYCLIC_SIGNALS","COORDINATED_UPDATE","FIELD_REPRODUCTION",
             "INTENDED_FUNCTIONALITY_SAFETY","INTEROPERABILITY","MULTI_APP",
             "MULTISTAGE_VEHICLE","OBSERVATIONS","ORDERED_SAMPLES","PRODUCT_LIFECYCLE",
             "RUNTIME_RELOCATION","SAMPLE_CONSUMER","SERVICE","SUPPLIER_EVIDENCE_EXCHANGE",
             "TRANSPORT","TSN","VIRTUAL_PHYSICAL_CORRELATION"}

def rows(path):
    with path.open(encoding="utf-8",newline="") as stream:return list(csv.DictReader(stream))

def evaluate(requirements,scopes,manifest):
    dictionary={r["Scope"]:r for r in scopes}
    require(len(dictionary)==len(scopes),"duplicate scope dictionary")
    ids={r["ID"] for r in requirements}
    require(len(ids)==len(requirements) and all(ids),"duplicate requirement")
    require(type(manifest) is dict and set(manifest)=={"schema","profile","provider","capabilities","links","external_ai","owner"} and
            type(manifest["schema"]) is int and manifest["schema"]==1,"manifest fields")
    profile=manifest["profile"];provider=manifest["provider"]
    require(profile in PROFILES and provider in ("native-zephyr","other-candidate","unresolved"),"profile or provider")
    require(type(manifest["owner"]) is str and 0<len(manifest["owner"])<=128,"owner")
    require(type(manifest["external_ai"]) is bool,"external AI allocation")
    known={s.split(":",1)[1] for s in dictionary if s.startswith("SELECTED:")}
    offered=manifest["capabilities"]
    require(type(offered) is list and all(type(x) is str and x in known-DERIVED for x in offered) and
            len(offered)==len(set(offered)),"unknown, duplicate or derived capability")
    selected=set(offered);links=manifest["links"]
    require(type(links) is list and all(x in ("UART","IPC") for x in links) and len(links)==len(set(links)),"selected links")
    require(not ("UART" in links and profile!="companion") and not ("IPC" in links and profile!="integrated"),"link/profile mismatch")
    if links:require("TRANSPORT" in selected,"link requires transport allocation")
    gaps=[]
    for capability in sorted(selected):
        for dependency in IMPLIES.get(capability,()):
            if dependency not in selected:gaps.append(f"{capability} requires {dependency}")
    if "AI_SAFETY" in selected and not ("EDGE_AI" in selected or manifest["external_ai"]):
        gaps.append("AI_SAFETY requires local or external AI")
    if "VIRTUAL_PROVIDER" in selected and not selected.intersection({"VIRTUAL_ECU","CO_SIMULATION"}):
        gaps.append("VIRTUAL_PROVIDER requires virtual ECU or co-simulation allocation")
    if provider=="other-candidate" and "OTHER_EXECUTION_PROVIDER" not in selected:
        gaps.append("other-candidate provider requires separate provider admission allocation")
    if provider=="native-zephyr" and "OTHER_EXECUTION_PROVIDER" in selected:
        gaps.append("native reference conflicts with other-provider allocation in single-deployment fixture")
    derived={"ZONE":profile=="zonal","EDGE_AI_OR_EXTERNAL_AI":"EDGE_AI" in selected or manifest["external_ai"]}
    derived["AI"]=derived["EDGE_AI_OR_EXTERNAL_AI"] or bool(selected.intersection({"AI_ASSISTED_DEV","AI_SAFETY"}))
    result=[]
    for r in requirements:
        scope=r["Scope"];allocation=r["Allocation_scope"]
        status="UNRESOLVED";reason="Scope requires independent allocation review."
        if scope not in dictionary:
            gaps.append("Unknown requirement scope: "+scope)
            reason="Unknown predicate."
        elif allocation in ("PORTFOLIO","RELEASE","PRODUCT_PROGRAM_OR_ENGINEERING_WORKFLOW"):
            # Never waive broader obligations using an image capability.
            status="SEPARATE_SCOPE_REVIEW";reason="Broader allocation; evaluate separately from this deployment."
        elif scope in ("ALL","CONFIGURATION"):
            status="APPLICABLE_CANDIDATE";reason="Unconditional within assigned configuration/reference scope."
        elif scope=="REFERENCE:NATIVE_ZEPHYR" and provider=="native-zephyr":
            status="APPLICABLE_CANDIDATE";reason="Selected native Zephyr reference."
        elif scope in ("Z","I","C:UART","I:IPC","G1-C-LAB"):
            matches={"Z":profile=="zonal","I":profile=="integrated",
                     "C:UART":profile=="companion" and "UART" in links,
                     "I:IPC":profile=="integrated" and "IPC" in links,
                     "G1-C-LAB":False}
            if matches[scope]:status="APPLICABLE_CANDIDATE";reason="Matching declared profile and link predicate."
            else:reason="Profile or dedicated lab allocation not established; exclusion not approved."
        elif scope.startswith("SELECTED:"):
            key=scope.split(":",1)[1]
            if key in CONDITIONAL:
                reason="Predicate requires an additional resolved allocation; selection alone is insufficient."
            elif key in selected or derived.get(key,False):
                status="APPLICABLE_CANDIDATE";reason="Declared or derived capability; independent applicability review open."
            else:reason="Capability not declared; absence is not an approved exclusion."
        result.append({"id":r["ID"],"verification_id":r["Verification_ID"],"scope":scope,
                       "allocation_scope":allocation,"owner":r["Owner"],"status":status,"reason":reason,
                       "independent_review":"OPEN","acceptance":"NOT RUN"})
    require(len(result)==len(ids),"requirement coverage")
    return {"schema":1,"manifest_sha256":sha(canonical(manifest)),"requirements_sha256":sha(canonical(requirements)),
            "scope_dictionary_sha256":sha(canonical(scopes)),"profile":profile,"provider":provider,
            "derived_capabilities":derived,"dependency_gaps":sorted(set(gaps)),
            "counts":dict(Counter(r["status"] for r in result)),"requirements":result,
            "admission":"BLOCKED_PENDING_INDEPENDENT_REVIEW","qualification_asserted":False,
            "limitations":"Candidate rules, not approved applicability. No not-applicable decisions; broader obligations remain separate. Conditional rules need resolved product allocations."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifest",type=Path);a=p.parse_args()
    require(0<a.manifest.stat().st_size<=65536,"manifest size")
    print(json.dumps(evaluate(rows(DIR/"Z12.csv"),rows(DIR/"SCOPE-DICTIONARY.csv"),
                              loads(a.manifest.read_text(encoding="utf-8"))),indent=2))
if __name__=="__main__":main()
