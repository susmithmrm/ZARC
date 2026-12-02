# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Resolve an observation-only topology from declared native inventories and product allocations.

No native configuration generation or physical authority. Native inventory extraction remains external.
"""
from copy import deepcopy
from graphlib import TopologicalSorter,CycleError
from lab_recording import require
from scoped_evidence import token,hexid,canonical,sha

def unique(rows,key,limit):
    require(type(rows) is list and 0<len(rows)<=limit,"inventory size")
    result={}
    for row in rows:
        require(type(row) is dict and token(row.get(key)) and row[key] not in result,"unique identity")
        result[row[key]]=row
    return result

def resolve(native,allocation):
    require(type(native) is dict and set(native)=={"schema","source_commit","source_sha256","nodes"} and
            native["schema"]==1 and hexid(native["source_commit"],40) and hexid(native["source_sha256"],64),"native inventory identity")
    nodes=unique(native["nodes"],"id",16)
    resources={};domains={}
    for nid,n in nodes.items():
        require(set(n)=={"id","board","resources","power_domains"} and token(n["board"]),"native node")
        for field,target in (("resources",resources),("power_domains",domains)):
            values=n[field]
            require(type(values) is list and len(values)<=64 and all(token(x) for x in values) and len(set(values))==len(values),"native resources")
            for value in values:target[(nid,value)]=None
    require(type(allocation) is dict and set(allocation)=={"schema","id","native_sha256","components","routes","wake_dependencies"} and
            allocation["schema"]==1 and token(allocation["id"]) and allocation["native_sha256"]==sha(canonical(native)),"allocation identity")
    components=unique(allocation["components"],"id",64)
    ports={};required=set()
    for cid,c in components.items():
        require(set(c)=={"id","version","node","owns","power_domain","ports"} and token(c["version"]) and c["node"] in nodes,"component allocation")
        require((c["node"],c["power_domain"]) in domains,"power domain unavailable")
        require(type(c["owns"]) is list and all(token(x) for x in c["owns"]) and len(c["owns"])==len(set(c["owns"])),"resource allocation")
        for p in c["owns"]:
            key=(c["node"],p)
            require(key in resources and resources[key] is None,"unknown or multiply owned resource")
            resources[key]=cid
        require(type(c["ports"]) is list and len(c["ports"])<=16,"port count")
        for p in c["ports"]:
            require(type(p) is dict and set(p)=={"id","direction","contract","version","required"} and
                    all(token(p[k]) for k in ("id","contract","version")) and p["direction"] in ("INPUT","OUTPUT") and
                    type(p["required"]) is bool and (not p["required"] or p["direction"]=="INPUT"),"port contract")
            key=(cid,p["id"]);require(key not in ports,"duplicate port");ports[key]=p
            if p["required"]:required.add(key)
    require(all(v is not None for v in resources.values()),"unowned allocated native resource")
    routes=[];connected=set()
    require(type(allocation["routes"]) is list and len(allocation["routes"])<=128,"route count")
    for route in allocation["routes"]:
        require(type(route) is dict and set(route)=={"source","sink","transport"} and route["transport"] in ("LOCAL","OBSERVATION_LINK"),"route fields")
        endpoints=[]
        for k in ("source","sink"):
            ep=route[k];require(type(ep) is list and len(ep)==2 and all(token(x) for x in ep),"endpoint")
            endpoints.append(tuple(ep))
        src,sink=endpoints
        require(src in ports and sink in ports and sink not in connected,"unknown endpoint or multiple producers")
        a,z=ports[src],ports[sink]
        require(a["direction"]=="OUTPUT" and z["direction"]=="INPUT" and
                (a["contract"],a["version"])==(z["contract"],z["version"]),"incompatible contract")
        local=components[src[0]]["node"]==components[sink[0]]["node"]
        require(route["transport"]==("LOCAL" if local else "OBSERVATION_LINK"),"transport placement")
        connected.add(sink);routes.append({**route,"contract":{"id":a["contract"],"version":a["version"]}})
    require(required<=connected,"required input missing")
    graph={key:set() for key in domains}
    require(type(allocation["wake_dependencies"]) is list and len(allocation["wake_dependencies"])<=128,"wake inventory")
    for edge in allocation["wake_dependencies"]:
        require(type(edge) is dict and set(edge)=={"domain","requires"},"wake edge")
        for k in ("domain","requires"):
            require(type(edge[k]) is list and len(edge[k])==2 and all(token(x) for x in edge[k]),"wake identity")
        a,z=tuple(edge["domain"]),tuple(edge["requires"])
        require(a in graph and z in graph and z not in graph[a],"unknown or duplicate wake dependency");graph[a].add(z)
    try:order=list(TopologicalSorter({k:sorted(graph[k]) for k in sorted(graph)}).static_order())
    except CycleError as e:raise ValueError("wake dependency cycle") from e
    return deepcopy({"schema":1,"id":allocation["id"],"native_sha256":allocation["native_sha256"],
            "allocation_sha256":sha(canonical(allocation)),"source_commit":native["source_commit"],
            "native_source_sha256":native["source_sha256"],
            "nodes":[nodes[k] for k in sorted(nodes)],"components":[components[k] for k in sorted(components)],
            "resource_owners":[{"node":k[0],"resource":k[1],"component":v} for k,v in sorted(resources.items())],
            "routes":sorted(routes,key=lambda x:(x["source"],x["sink"])),
            "wake_order":[list(k) for k in order],"qualification_asserted":False,"admission":"none"})

def render(graph):
    """Deterministic plain-text architecture inventory from the resolved graph."""
    lines=["# "+graph["id"],"","Native inventory: "+graph["native_sha256"],"Allocation: "+graph["allocation_sha256"],"",
           "## Components"]
    for c in graph["components"]:lines.append("- "+c["id"]+"@"+c["version"]+" on "+c["node"]+" / "+c["power_domain"])
    lines.extend(["","## Routes"])
    for r in graph["routes"]:lines.append("- "+".".join(r["source"])+" -> "+".".join(r["sink"])+" ("+r["transport"]+", "+r["contract"]["id"]+"@"+r["contract"]["version"]+")")
    lines.extend(["","## Ownership"])
    for r in graph["resource_owners"]:lines.append("- "+r["node"]+"/"+r["resource"]+": "+r["component"])
    lines.extend(["","## Wake order","- "+" -> ".join("/".join(x) for x in graph["wake_order"]),"","Declared inventory only; no physical validation.",""])
    return "\n".join(lines)
