"""Deterministic, fail-closed composition of declared candidate service capabilities."""
# SPDX-License-Identifier: MIT
from engineering.local_exchange.serialization import sha256_object

MAX_SERVICES=64
MAX_BUDGET=2**31-1
BUDGETS=("ram_bytes","flash_bytes","cpu_permille")
ENVIRONMENTS={"SIL","SYNTHETIC_HOST"}
def name(value):
    return isinstance(value,str) and 0<len(value)<=80 and all(c.isascii() and (c.isalnum() or c in "-_.") for c in value)

def integer(value, maximum=MAX_BUDGET):
    return type(value) is int and 0<=value<=maximum

def unique_names(values):
    return isinstance(values,list) and all(name(v) for v in values) and len(values)==len(set(values))

def exact(obj,keys):
    if not isinstance(obj,dict) or set(obj)!=set(keys):
        raise ValueError(f"unknown or missing configuration keys: {sorted(keys)}")

def topo(dependencies):
    if any(not set(v)<=set(dependencies) or k in v for k,v in dependencies.items()):
        raise ValueError("unresolved or self dependency")
    done=[]
    while len(done)<len(dependencies):
        ready=sorted(k for k,v in dependencies.items() if k not in done and set(v)<=set(done))
        if not ready: raise ValueError("cyclic dependency")
        done.extend(ready)
    return done

def resolve(manifest):
    exact(manifest,("schema","target","environment","execution_mode","capabilities","budgets","services"))
    if manifest["schema"]!="zarc.alpha-composition/1" or not name(manifest["target"]) or manifest["environment"] not in ENVIRONMENTS:
        raise ValueError("unadmitted target or environment")
    if manifest["execution_mode"] not in ("native-sil","isolated-host"):
        raise ValueError("unsupported execution mode")
    if (manifest["environment"]=="SIL")!=(manifest["execution_mode"]=="native-sil"):
        raise ValueError("contradictory environment and mode")
    caps=manifest["capabilities"]
    if not isinstance(caps,dict) or not caps or any(not name(k) or type(v) is not bool for k,v in caps.items()):
        raise ValueError("unknown capability predicate")
    budgets=manifest["budgets"]
    exact(budgets,BUDGETS)
    if any(not integer(v,1000 if k=="cpu_permille" else MAX_BUDGET) for k,v in budgets.items()):
        raise ValueError("invalid resource budget")
    services=manifest["services"]
    if not isinstance(services,list) or not 1<=len(services)<=MAX_SERVICES:
        raise ValueError("invalid service inventory")
    by_id={}; resources={}; totals=dict.fromkeys(BUDGETS,0)
    for service in services:
        exact(service,("id","version","selected","mandatory","requires","dependencies","resources","allocation"))
        sid=service["id"]
        if not name(sid) or sid in by_id or not name(service["version"]):
            raise ValueError("duplicate or invalid service identity")
        if type(service["selected"]) is not bool or type(service["mandatory"]) is not bool:
            raise ValueError("invalid selection")
        if any(not unique_names(service[k]) for k in ("requires","dependencies","resources")):
            raise ValueError("invalid requirement/dependency/resource inventory")
        if not set(service["requires"])<=set(caps):
            raise ValueError("unknown capability")
        if service["mandatory"] and not service["selected"]:
            raise ValueError("mandatory service omitted")
        allocation=service["allocation"];exact(allocation,BUDGETS)
        if any(not integer(v) for v in allocation.values()): raise ValueError("invalid allocation")
        by_id[sid]=service
        if not service["selected"]: continue
        if any(not caps[c] for c in service["requires"]): raise ValueError("selected capability unavailable")
        for r in service["resources"]:
            if r in resources: raise ValueError("conflicting resource ownership")
            resources[r]=sid
        for k in BUDGETS:
            totals[k]+=allocation[k]
            if totals[k]>budgets[k]: raise ValueError(f"over budget: {k}")
    selected={k:v for k,v in by_id.items() if v["selected"]}
    if not selected: raise ValueError("empty composition")
    order=topo({k:v["dependencies"] for k,v in selected.items()})
    return {"schema":"zarc.alpha-resolved/1","manifest_sha256":sha256_object(manifest),
            "target":manifest["target"],"environment":manifest["environment"],"start_order":order,
            "resources":resources,"totals":totals,"budgets":budgets,
            "selected_versions":{k:v["version"] for k,v in sorted(selected.items())},
            "acceptance":"NOT RUN","measured_schedulability":False}
