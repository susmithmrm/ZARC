# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local read-only observation catalog derived from validated composition v2.

The fixture mapping is explicit and scoped to the supplied reference composition.
No runtime discovery, device access or production authorization.
"""
import argparse
import json
from pathlib import Path
from compose import validate as compose
from lab_recording import require,load
from reference_lab import verify_oracle,ROOT
from scoped_evidence import canonical,sha

REFERENCE=ROOT/"examples/thermal/composition.json"
METRICS=("cpu","memory","task_progress","communication","io","power","storage","update")

def inventory(data):
    require(type(data) is dict and data.get("schema")==2,"composition v2 required")
    resolved=compose(data)
    objects={}
    def add(key,kind,owner,detail):
        require(key not in objects and len(objects)<512,"object identity or capacity")
        objects[key]={"kind":kind,"owner":owner,"descriptor":detail,
                      "visibility":"UNAVAILABLE","reason":"NO_ALLOCATED_OBSERVATION",
                      "observation":None}
    node=data["node"]["id"]
    add("deployment:"+node,"deployment_unit","platform-review",{"placement":data["node"]["placement"],"admission":"none"})
    packages={(p["id"],p["version"]):p for p in data["packages"]}
    contracts={(c["id"],c["version"]):c for c in data["contracts"]}
    for item in data["instances"]:
        name=item["id"];p=packages[(item["package"],item["version"])]
        add("component:"+name,"component",name,{"package":p["id"],"version":p["version"]})
        # Composition does not enumerate native service instances. Do not invent them.
        add("service-scope:"+name,"service_scope",name,{"native_service_inventory":"NOT_DECLARED"})
        for port in p["ports"]:
            c=contracts[(port["contract"],port["version"])]
            add("interface:"+name+":"+port["id"],"interface",name,
                {"contract":c["id"],"version":c["version"],"unit":c["unit"],"clock":c["clock"],
                 "max_age_ms":c["max_age_ms"],"direction":port["direction"]})
    for resource,owner in resolved["resource_owners"].items():
        add("resource:"+resource,"resource",owner,{"exclusive_owner":owner,"physical_feedback":"NOT_DECLARED"})
    for binding in resolved["bindings"]:
        a,z=binding["source"],binding["sink"]
        key="route:"+a["instance"]+":"+a["port"]+":"+z["instance"]+":"+z["port"]
        add(key,"route",a["instance"],binding)
    return resolved,objects

def catalog(data,record=None,receipt_age_ms=None):
    resolved,objects=inventory(data)
    composition_sha=sha(canonical(data))
    provenance=None
    # This fixture deliberately does not infer a live per-instance binding from the
    # composition. Only the exact checked-in reference has a declared local projection.
    if record is not None:
        from lab_recording import validate
        validate(record);verify_oracle(record["frames"],record["scenario"])
        require(type(receipt_age_ms) is int and 0<=receipt_age_ms<=2**53-1,"caller receipt age")
        require(data==json.loads(REFERENCE.read_text(encoding="utf-8")),"no record mapping for composition")
        f=record["frames"][-1]
        provenance={k:record[k] for k in ("source_commit","binary_sha256","provider","scenario")}
        provenance["record_sha256"]=sha(canonical(record))
        for key,field,quality in (
            ("interface:source:temperature","temperature_mc",f["input_quality"]==1 and f["fault"]==0),
            ("interface:control:demand","simulated_demand_permille",f["fault"]==0)):
            obj=objects[key];limit=obj["descriptor"]["max_age_ms"]
            if receipt_age_ms>limit:
                obj["reason"]="STALE_CALLER_RECEIPT"
            elif not quality:
                obj["reason"]="INVALID_OR_FAULTED_REFERENCE"
            else:
                obj.update(visibility="LOCAL_SYNTHETIC_RECORD",reason="RECORDED_NOT_LIVE",
                           observation={"value":f[field],"logical_ms":f["now_ms"],"generation":f["generation"],
                                        "receipt_age_ms":receipt_age_ms,"unit":obj["descriptor"]["unit"]})
    # Explicit unavailable states for selected indicator classes; the composition
    # contains declared budgets, not measured per-component CPU or memory use.
    indicators={k:{"status":"UNAVAILABLE","reason":"NO_ALLOCATED_MEASURED_SOURCE",
                   "value":None,"sampling":"NOT_DECLARED","owner":"platform-review"}
                for k in METRICS}
    return {"schema":1,"composition_sha256":composition_sha,"node":resolved["node"],
            "declared_budgets":{"memory_bytes":resolved["declared_memory_bytes"],"cpu_permille":resolved["declared_cpu_permille"]},
            "objects":dict(sorted(objects.items())),"indicators":indicators,"record_provenance":provenance,
            "access":"LOCAL_FIXTURE_ONLY","qualification_asserted":False,"admission":"none",
            "limits":"Static composition objects and explicit visibility limits. No native service discovery, actual resource health, production access enforcement or live measurement."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("composition",type=Path)
    p.add_argument("--record",type=Path);p.add_argument("--receipt-age-ms",type=int)
    a=p.parse_args()
    require(0<a.composition.stat().st_size<=1024*1024,"composition size")
    from lab_recording import loads
    print(json.dumps(catalog(loads(a.composition.read_text(encoding="utf-8")),
                             None if a.record is None else load(a.record),a.receipt_age_ms),indent=2))
if __name__=="__main__":main()
