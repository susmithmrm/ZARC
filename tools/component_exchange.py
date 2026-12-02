# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Local declarative component exchange profile; no identity authentication or network service."""
from lab_recording import require
from compose import validate, CompositionError
from scoped_evidence import token,hexid,canonical,sha

def metadata_view(package,recipient,grants):
    require(type(package) is dict and set(package)=={"id","version","owner","sha256","public_metadata","private_payload"},
            "package fields")
    require(all(token(package[k]) for k in ("id","version","owner")) and hexid(package["sha256"],64),"package identity")
    require(token(recipient) and type(grants) is list and len(grants)<=32,"recipient or grants")
    require(type(package["public_metadata"]) is dict and set(package["public_metadata"])=={"profile","description"} and
            token(package["public_metadata"]["profile"]) and type(package["public_metadata"]["description"]) is str
            and len(package["public_metadata"]["description"])<=512,"public metadata")
    matches=[]
    for g in grants:
        require(type(g) is dict and set(g)=={"owner","recipient","package","version","scope","authority_ref"} and
                all(token(v) for v in g.values()) and g["scope"]=="METADATA_ONLY","grant schema")
        if (g["owner"],g["recipient"],g["package"],g["version"])==(package["owner"],recipient,package["id"],package["version"]):
            matches.append(g)
    require(len(matches)<=1,"ambiguous grants")
    # Only metadata is projected, even for the source organization.
    if not matches:return {"status":"DENIED","recipient":recipient,"qualification_asserted":False}
    return {"status":"DECLARED_METADATA_VIEW","recipient":recipient,"owner":package["owner"],"package":package["id"],
            "version":package["version"],"sha256":package["sha256"],"metadata":dict(package["public_metadata"]),
            "authority_ref":matches[0]["authority_ref"],"authority_verified":False,"qualification_asserted":False}

def conformance(candidate,expected_digest,component,version):
    require(type(candidate) is dict and candidate.get("schema")==2,"only composition v2 profile")
    require(hexid(expected_digest,64) and sha(canonical(candidate))==expected_digest,"candidate identity")
    require(token(component) and token(version) and type(candidate.get("packages")) is list and
            sum(type(p) is dict and p.get("id")==component and p.get("version")==version for p in candidate["packages"])==1,
            "selected component/version identity")
    try:
        result=validate(candidate)
        status="COMPATIBLE_WITH_FIXTURE";reason="composition-v2 structural contract"
    except (CompositionError,KeyError,TypeError) as error:
        result=None;status="INCOMPATIBLE_WITH_FIXTURE";reason=str(error)[:512]
    return {"schema":1,"profile":"composition-v2-local","fixture_version":"1.0.0",
            "candidate_sha256":expected_digest,"component":component,"version":version,"status":status,"reason":reason,
            "result":result,"independent_review":"OPEN","qualification_asserted":False}

def ecosystem_record(component,version,profile,disposition,report=None):
    require(all(token(x) for x in (component,version,profile)),"component identity")
    require(disposition in ("FIXTURE_COMPATIBLE","FIXTURE_INCOMPATIBLE","WITHDRAWN","UNREVIEWED"),"disposition")
    if disposition.startswith("FIXTURE_"):
        require(type(report) is dict and report.get("profile")==profile and
                report.get("component")==component and report.get("version")==version and
                report.get("qualification_asserted") is False and hexid(report.get("candidate_sha256"),64)
                and report.get("status")==("COMPATIBLE_WITH_FIXTURE" if disposition=="FIXTURE_COMPATIBLE" else "INCOMPATIBLE_WITH_FIXTURE"),
                "report/disposition mismatch")
        report_hash=sha(canonical(report))
    else:
        require(report is None,"no current fixture claim")
        report_hash=None
    return {"schema":1,"component":component,"version":version,"profile":profile,
            "disposition":disposition,"report_sha256":report_hash,"endorsement":False,
            "qualification_asserted":False,"independent_review":"OPEN",
            "limits":"Local structural fixture only; no independently admitted product or protocol."}
