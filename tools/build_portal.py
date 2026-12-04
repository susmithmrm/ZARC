# SPDX-License-Identifier: MIT
"""Build a static engineering portal from tracked documents and actual host evidence."""
import argparse
import csv
import hashlib
import html
import json
import os
from pathlib import Path
import posixpath
import re
import runpy
import shutil
import subprocess
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt
from build_pages import ROOT, build as landing, inventory, Links
from reference_lab import run, SCENARIOS
from host_measurement import measure
from provider_evidence import collect, hosts, KINDS
from native_build_facts import combine as board_facts, BOARDS
from lab_recording import load as load_record
from workstream_inventory import plan as plan_lanes

REPO = "https://github.com/zarc-labs/ZARC"
NAV = {"index.html":"Home","platform.html":"Platform","solutions.html":"Solutions","architecture.html":"Architecture",
       "laboratory.html":"Lab","requirements.html":"Requirements","evidence.html":"Evidence",
       "hardware.html":"Hardware","benchmarks.html":"Benchmarks","documentation.html":"Docs",
       "roadmap.html":"Roadmap","research.html":"Research","releases.html":"Releases",
       "evaluators.html":"Evaluators","search.html":"Search","about.html":"About"}
def esc(x):
    return html.escape(str(x), quote=True)

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()

def readcsv(path):
    with (ROOT/path).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))

def writejson(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def source(rev,path):
    return REPO+"/blob/"+rev+"/"+quote(path,safe="/")

def doc_url(path):
    return "doc-"+re.sub(r"[^A-Za-z0-9_.-]","-",path.replace("/","--"))+"-"+hashlib.sha256(path.encode()).hexdigest()[:10]+".html"

def link(url,label):
    return '<a href="'+esc(url)+'">'+esc(label)+'</a>'

def navigation():
    return '<nav aria-label="Portal pages" class="portal-nav">'+ " ".join(link(p,t) for p,t in NAV.items())+'</nav>'

def page(title,body,rev,lang="en"):
    return ('<!doctype html><html lang="'+lang+'"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="description" content="ZARC automotive engineering reference and evidence">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\' \'wasm-unsafe-eval\'; style-src \'self\'; img-src \'self\' data:; connect-src \'self\'; object-src \'none\'; base-uri \'none\'">'
            '<title>'+esc(title)+' | ZARC</title><link rel="stylesheet" href="styles.css">'
            '<link rel="stylesheet" href="portal.css"></head><body><a class="skip" href="#main">Skip to content</a>'
            '<header class="portal-header"><div class="wrap"><a class="portal-brand" href="index.html">ZARC / ENGINEERING PORTAL</a>'
            +navigation()+'</div></header><main id="main" class="wrap portal-main"><h1>'+esc(title)+'</h1>'+body+
            '</main><footer class="wrap portal-footer">Reference only · no production qualification · checkout '
            +link(REPO+"/commit/"+rev,rev[:12])+'</footer><script type="module" src="portal.js"></script></body></html>')

def table(headers,rows):
    return '<div class="table-scroll" tabindex="0" role="region" aria-label="Engineering data table"><table><thead><tr>'+''.join('<th scope="col">'+esc(h)+'</th>' for h in headers)+\
        '</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'

def docs_list(paths):
    return '<ul class="doc-list">'+''.join('<li>'+link(doc_url(p),p)+'</li>' for p in paths)+'</ul>'

def slug(s):
    return re.sub(r"[^\w-]","",re.sub(r"\s","-",s.strip().lower()),flags=re.UNICODE) or "section"

def render_documents(out,rev,paths,historical=False):
    prefix='history-'+rev[:12]+'-' if historical else ''
    def url(path):return prefix+doc_url(path)
    md=MarkdownIt("commonmark",{"html":False}).enable("table")
    parsed={}; anchors={}; search=[]
    for path in paths:
        raw=(subprocess.check_output(["git","show",rev+":"+path],cwd=ROOT).decode("utf-8") if historical else (ROOT/path).read_text(encoding="utf-8"))
        raw=re.sub(r"<!--\s*SPDX-[\s\S]*?-->\s*","",raw)
        tokens=md.parse(raw); seen={'main'}
        for i,t in enumerate(tokens):
            if t.type=="heading_open":
                base=slug(tokens[i+1].content); anchor=base; count=0
                while anchor in seen:
                    count+=1; anchor=base+"-"+str(count)
                seen.add(anchor);t.attrSet("id",anchor)
                # The portal page supplies the sole h1.
                if t.tag=="h1":t.tag="h2";tokens[i+2].tag="h2"
        parsed[path]=(raw,tokens);anchors[path]=seen
    for path,(raw,tokens) in parsed.items():
        def walk(items):
            for t in items:
                if t.type in ("link_open","image"):
                    attr="href" if t.type=="link_open" else "src"
                    href=t.attrGet(attr)
                    if href:
                        u=urlsplit(href)
                        target=None
                        if href.startswith(REPO+"/blob/main/"):
                            target=unquote(u.path.split("/blob/main/",1)[1])
                        elif not u.scheme and not u.netloc:
                            target=posixpath.normpath(posixpath.join(posixpath.dirname(path),unquote(u.path))) if u.path else path
                        if target is not None:
                            frag=unquote(u.fragment)
                            if target in parsed and (not frag or frag in anchors[target]):
                                dest=url(target)+("#"+quote(frag,safe="-_") if frag else "") if t.type=="link_open" else "image-unavailable.svg"
                            elif t.type=="image" and target in assets:
                                dest=assets[target]
                            else:
                                dest=source(rev,target)+("#"+quote(frag,safe="-_") if frag else "") if t.type=="link_open" else "image-unavailable.svg"
                            t.attrSet(attr,dest)
                        elif t.type=="image":
                            # Never load remote images automatically.
                            t.attrSet("src","image-unavailable.svg")
                if t.children:walk(t.children)
        assets={}
        # Only tracked, bounded raster images are copied into Pages.
        for p in ([] if historical else tracked_images):
            name="asset-"+hashlib.sha256(p.encode()).hexdigest()[:20]+Path(p).suffix.lower()
            assets[p]=name
            if not (out/name).exists():shutil.copyfile(ROOT/p,out/name)
        walk(tokens)
        title=next((tokens[i+1].content for i,t in enumerate(tokens) if t.type=="heading_open"),path)
        body='<p class="meta">'+link(source(rev,path),"Canonical source")+" · "+esc(path)+'</p><article class="prose">'+md.renderer.render(tokens,md.options,{})+'</article>'
        (out/url(path)).write_text(page(title,body,rev),encoding="utf-8")
        search.append({"title":title,"path":path,"url":url(path),"text":raw})
    return search

def copy_three(three,dest):
    """Publish only the selected module closure; keep package licensing."""
    three=three.resolve()
    package=json.loads((three/'package.json').read_text(encoding='utf-8'))
    if package.get('version')!='0.180.0':raise ValueError('unexpected Three.js package version')
    pending=[three/name for name in ('build/three.module.js','examples/jsm/controls/OrbitControls.js',
                                    'examples/jsm/loaders/GLTFLoader.js','examples/jsm/exporters/GLTFExporter.js')]
    seen=set()
    imports=re.compile(r"""(?:\bfrom\s*|\bimport\s*(?:\(\s*)?)["']([^"']+)["']""")
    while pending:
        path=pending.pop().resolve()
        if path in seen:continue
        if not path.is_relative_to(three) or not path.is_file() or path.suffix!='.js':
            raise ValueError('missing or out-of-package Three.js module: '+str(path))
        seen.add(path);target=dest/path.relative_to(three);target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,target)
        for spec in imports.findall(path.read_text(encoding='utf-8')):
            if spec.startswith(('./','../')):pending.append(path.parent/spec)
            elif spec=='three':pending.append(three/'build/three.module.js')
            elif spec.startswith('three/addons/'):pending.append(three/'examples/jsm'/spec[len('three/addons/'):])
    shutil.copyfile(three/'LICENSE',dest/'LICENSE')
    return len(seen)

tracked_images=[]
def build(output,binary=None,wasm=None,three=None,provider_inputs=None,board_inputs=None):
    global tracked_images
    output=output.resolve()
    if output.exists() and any(output.iterdir()):raise ValueError('use an empty portal output directory; stale evidence must not survive a rebuild')
    landing(output)
    rev=git("rev-parse","HEAD")
    paths=git("ls-files","--","*.md").splitlines()
    tracked_images=[p for p in git("ls-files").splitlines() if Path(p).suffix.lower() in (".png",".jpg",".jpeg",".webp") and (ROOT/p).stat().st_size<=2_000_000]
    for name in ("portal.css","portal.js","image-unavailable.svg","architecture-illustration.svg"):
        shutil.copyfile(ROOT/"site"/name,output/name)
    shutil.copyfile(ROOT/'LICENSE',output/'license.txt')
    search=render_documents(output,rev,paths)
    candidate=json.loads((ROOT/'docs/requirements-v2/CANDIDATE.json').read_text(encoding='utf-8'))
    historical_rev=candidate['published_predecessor']
    if not re.fullmatch(r'[a-f0-9]{40}',historical_rev):raise ValueError('invalid published revision')
    historical=[]
    if subprocess.run(['git','cat-file','-e',historical_rev+'^{commit}'],cwd=ROOT,capture_output=True).returncode==0:
        history_paths=[p for p in git('ls-tree','-r','--name-only',historical_rev).splitlines() if p.endswith('.md')]
        historical=render_documents(output,historical_rev,history_paths,historical=True)
    history_links='<p>Historical checkout unavailable in this shallow clone.</p>' if not historical else '<ul>'+''.join('<li>'+link(d['url'],d['title'])+' · '+esc(d['path'])+'</li>' for d in historical)+'</ul>'
    search.extend([{**r,'title':'Historical 1.1.0 — '+r['title']} for r in historical])
    from zonal_graph import resolve
    fixture=runpy.run_path(str(ROOT/'tests/test_zonal_graph.py'))['fixture']
    writejson(output/'architecture.json',{key:resolve(*fixture(distributed)) for key,distributed in [('local',False),('zonal',True)]})
    counts=inventory()
    regs=readcsv("requirements/CURRENT-IMPLEMENTATION.csv")
    model={r["ID"]:r for r in readcsv("docs/requirements-v2/Z12.csv")}
    if set(model)!={r["Requirement_ID"] for r in regs}:raise ValueError("requirement inventory mismatch")
    requirements=[{**model[r["Requirement_ID"]],**r} for r in regs]
    writejson(output/"requirements.json",{"source_commit":rev,"rows":requirements})
    lane_plan=plan_lanes(list(model.values()),regs,readcsv('requirements/WORK-PACKAGES.csv'),30)
    writejson(output/'workstreams.json',{**lane_plan,'source_commit':rev})
    lane_rows=[]
    for lane in lane_plan['lanes']:
        req=lane['requirements'];mapped=sum(r['mapping_status']=='CANDIDATE_PARTIAL' for r in req)
        lane_rows.append([esc(lane['lane_id']),esc(lane['domain']),str(len(req)),str(mapped),str(len(req)-mapped),link('requirements.html?q='+quote(lane['work_package']),'Work package requirements')])
    lane_table=table(['Planning lane','Domain','Total','Mapped','Unmapped','Trace'],lane_rows)
    for r in requirements:
        search.append({"title":r["Requirement_ID"],"path":"Requirements","url":"requirements.html?q="+quote(r["Requirement_ID"]),"text":" ".join(r.values())})
    writejson(output/"search.json",search)
    records={};native_records={};metrics=None;comparison=None;boards=None
    if board_inputs:
        boards=board_facts([board_inputs/('build-only-'+board) for board in BOARDS])
        if boards['source_commit']!=rev or boards['physical_execution']!='NOT RUN' or boards['qualification_asserted'] is not False:raise ValueError('board build evidence identity or scope mismatch')
        writejson(output/'evidence'/'board-build-facts.json',boards)
    if provider_inputs:
        if not binary:raise ValueError('provider comparison requires host recording')
        retained_host=hosts(provider_inputs/'combined-native')
        comparison=collect(retained_host,{k:provider_inputs/('combined-'+k) for k in KINDS})
        if comparison['source_commit']!=rev or not comparison['all_present']:raise ValueError('provider evidence revision or completeness mismatch')
        writejson(output/'evidence'/'provider-comparison.json',comparison)
    if binary:
        for scenario in SCENARIOS:
            rec=run(binary,scenario)
            if rec["source_commit"]!=rev:raise ValueError("record revision mismatch")
            records[scenario]=rec
            writejson(output/"evidence"/(scenario+".json"),rec)
        metrics=measure(binary,repetitions=20)
        if metrics["source_commit"]!=rev:raise ValueError("measurement revision mismatch")
        writejson(output/"evidence"/"host-measurement.json",metrics)
    if comparison:
        # Compare actual host execution to the retained same-revision oracle records, not binary hashes across builds.
        for scenario,record in records.items():
            if record['frames']!=retained_host[scenario]['frames']:raise ValueError('Pages host/provider frame mismatch')
            native=load_record(provider_inputs/'combined-native'/(scenario+'.json'))
            if native['source_commit']!=rev or native['frames']!=record['frames']:raise ValueError('native published recording mismatch')
            native_records[scenario]=native
            writejson(output/'evidence'/('native-'+scenario+'.json'),native)
    if wasm:shutil.copyfile(wasm,output/"controller.wasm")
    # Use the original reference viewer, with same-origin recorded inputs; public page has no native service.
    if three and records:
        twin=output/"twin";twin.mkdir(exist_ok=True)
        for f in ("index.html","twin.js","contracts.js"):shutil.copyfile(ROOT/"lab/twin"/f,twin/f)
        pkg=twin/"node_modules/three";pkg.mkdir(parents=True,exist_ok=True)
        print("Published Three.js module closure:",copy_three(three,pkg))
        # Use the tested import control, not a separate renderer.
        shutil.copyfile(ROOT/"site/twin-bootstrap.js",twin/"auto.js")
        h=(twin/"index.html").read_text(encoding="utf-8")
        h=h.replace('<button id="live-start">','<p><a href="../laboratory.html">Back to portal</a> · <a href="node_modules/three/LICENSE">Three.js license</a></p><label>Published recording <select id="sample"><option>nominal</option><option>stale</option><option>invalid</option><option>duplicate</option></select></label><p>Public hosting only replays recordings. Local live mode requires the separately started loopback reference service.</p><button hidden id="live-start">').replace('<button id="live-stop"','<button hidden id="live-stop"').replace('</body>','<script type="module" src="auto.js"></script></body>')
        if native_records:
            h=h.replace('</select></label>', ''.join('<option value="native-'+esc(s)+'">Zephyr native_sim — '+esc(s)+'</option>' for s in native_records)+'</select></label>',1)
        (twin/"index.html").write_text(h,encoding="utf-8")
    manifest={"source_commit":rev,"qualification_asserted":False,"artifacts":[],"publication_scope":"full" if comparison and boards else 'partial',"workflow_run_id":None}
    run_id=os.environ.get('GITHUB_RUN_ID','')
    if os.environ.get('GITHUB_ACTIONS')=='true' and re.fullmatch(r'[0-9]+',run_id):manifest['workflow_run_id']=run_id
    for path in sorted((output/"evidence").glob("*.json")):
        manifest["artifacts"].append({"path":path.relative_to(output).as_posix(),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    if wasm:manifest["artifacts"].append({"path":"controller.wasm","sha256":hashlib.sha256((output/"controller.wasm").read_bytes()).hexdigest()})
    writejson(output/"evidence-manifest.json",manifest)
    header=(ROOT/'include/zarc/control.h').read_text(encoding='utf-8')
    api_signatures=re.findall(r'(?m)^([a-zA-Z_][\w\s]*?\s+zarc_[a-z_]+\([^;]+\));',header)
    if not api_signatures:raise ValueError('public C API declarations unavailable')
    api_index='<ul>'+''.join('<li><code>'+esc(s)+'</code></li>' for s in api_signatures)+'</ul>'
    run_link=('<p>Workflow: '+link(REPO+'/actions/runs/'+run_id,'Publication run '+run_id)+'</p>') if manifest['workflow_run_id'] else '<p>Local build; no CI run asserted.</p>'
    hardware_rows=[]
    for board,vendor in [('nucleo_f446re','STMicroelectronics'),('frdm_k64f','NXP')]:
        report=next((r for r in boards['boards'] if r['board']==board),None) if boards else None
        hardware_rows.append([board,vendor,'Arm Cortex-M4','BUILD_ONLY — verified build' if report else 'BUILD_ONLY — candidate, evidence not published','NOT RUN',esc(report['artifact_sha256']['zephyr.elf'][:16]) if report else 'Unavailable'])
    hardware_detail=('<p>'+link('evidence/board-build-facts.json','Download verified native build facts and artifact digests')+'</p>') if boards else '<p>No exact-revision board artifacts are included in this build.</p>'
    provider_rows=[]
    for key,label,wf in [('native','Zephyr native_sim','native-replay.yml'),('qemu','QEMU','qemu-reference.yml'),('renode','Renode','renode-reference.yml'),('silkit','SIL Kit','silkit-reference.yml')]:
        state=comparison['providers'][key]['status'] if comparison else 'NOT PUBLISHED HERE'
        provider_rows.append([esc(label),esc(state),link(REPO+'/actions/workflows/'+wf,'Inspect workflow')])
    provider_detail=('<p>'+link('evidence/provider-comparison.json','Download verified provider inventory')+'</p><p>Four providers matched the same logical frame oracle on this exact revision; no physical equivalence or qualification.</p>') if comparison else '<p>This build did not request full provider publication; missing evidence remains explicit.</p>'
    provider_detail+=run_link
    frame_table=table(['Scenario','Step','Temperature (m°C)','Demand (‰)','Fault'],[[esc(s),esc(f['generation']),esc(f['temperature_mc']),esc(f['simulated_demand_permille']),esc(f['fault'])] for s,r in records.items() for f in r['frames']]) if records else ''
    snapshot_path = "docs/requirements/5.0.0"
    snapshot = ""
    if (ROOT / snapshot_path / "manifest.json").is_file():
        counts_5 = json.loads((ROOT / snapshot_path / "manifest.json").read_text(encoding="utf-8"))["counts"]
        status_5 = json.loads((ROOT / snapshot_path / "approval.json").read_text(encoding="utf-8"))["decision"]["status"]
        snapshot = (
            '<h2>Requirements 5.0.0</h2><p>'
            + esc(f"{counts_5['requirements']} controlled requirements and {counts_5['clauses']} scoped clauses. Recorded approval status: {status_5}.")
            + '</p><p>' + link(doc_url(snapshot_path + "/README.md"), "Scope and authority")
            + ' · ' + link(source(rev, snapshot_path + "/requirements.csv"), "Canonical CSV")
            + ' · ' + link(source(rev, snapshot_path + "/approval.json"), "Approval record")
            + ' · ' + link(source(rev, snapshot_path + "/SRS-5.0.0.pdf"), "SRS PDF")
            + ' · ' + link(source(rev, snapshot_path + "/SRS-5.0.0.docx"), "SRS Word")
            + '</p>'
        )
    pages={
      "platform.html":("Platform",'<p class="lede-dark">Portable automotive function logic, explicit composition, native execution, observation and evidence — not a new operating system.</p>'+docs_list([p for p in paths if p in ["docs/architecture.md","docs/composition.md","docs/contracts.md","docs/delivery.md","docs/service-lifecycle.md","docs/feature-isolation.md","docs/component-exchange.md"]])),
      "solutions.html":("Automotive engineering solutions",'<p>Reference use cases for OEMs, Tier-1 suppliers, software teams and independent assessors. No customer adoption or production qualification is implied.</p>'+table(["Engineering problem","ZARC candidate workflow","Evidence boundary"],[["Integration complexity","Typed contracts and explicit composition","Single-node and declared zonal fixtures"],["Platform portability","Portable C, native Zephyr and virtual providers","Logical agreement and build-only board candidates"],["Troubleshooting and lifecycle","Observation, diagnostic policy, incident reproduction","Bounded synthetic experiments"],["Verification and review","Requirements trace and scoped evidence","No formal product acceptance"]])+docs_list(["docs/portal-case-studies.md","docs/composition.md","docs/evaluation.md","docs/assurance.md"])),
      "architecture.html":("Architecture explorer",'<p>Explore a declared synthetic allocation. The browser does not generate native configuration or authorize deployment.</p><figure class="architecture-figure"><img src="architecture-illustration.svg" alt="Illustrative vehicle zones and a central engineering flow; not an actual component placement"><figcaption>Conceptual vehicle context, separate from the resolved synthetic fixture below.</figcaption></figure><label>Layout <select id="layout"><option value="local">Single node</option><option value="zonal">Two zones</option></select></label><label>Component <select id="component"><option>sensor</option><option>observer</option></select></label><div id="graph" class="diagram" aria-live="polite"></div><pre id="allocation"></pre>'+docs_list(["docs/zonal-graph.md","docs/architecture.md","docs/observation-link.md"])),
      "laboratory.html":("Virtual laboratory",'<p>Actual host recordings, optional browser C execution and local native/virtual services are distinct.</p>'+('<p>'+link("twin/index.html","Open recorded 3D demonstration")+'</p>' if three and records else '<p>Recorded 3D unavailable in this build.</p>')+'<section><h2>Browser C reference</h2><p>Original portable C compiled to WebAssembly, synthetic input only; no physical authority.</p><label>Temperature (°C) <input id="temperature" type="number" min="-40" max="125" step="1" value="45"></label><label><input id="quality" type="checkbox" checked> Valid sample</label><button id="step" disabled>Step controller</button> <button id="reset" disabled>Reset</button><p id="wasm-status" role="status">Loading module or unavailable.</p></section><h2>Local running simulation</h2><p>The public site cannot execute native providers. Run the loopback-only service with the built portal on your machine. The local viewer uses same-origin observation streaming; no cross-origin or physical control is attempted.</p><pre>python tools/live_reference.py build/zarc_record --scenario invalid --portal-dir build/pages</pre><p>'+link("http://127.0.0.1:8766/portal/twin/?live=1","Open local running viewer (only after starting the service)")+'</p>'+docs_list(["docs/live-reference.md","docs/native-twin-stream.md","docs/seeded-native.md","docs/chrono-controller-loop.md","docs/combined-provider.md"])),
      "requirements.html":("Requirements explorer",snapshot+'<h2>2.0.0 implementation candidate</h2><p>These mappings apply to the 2.0.0 candidate. They do not provide 5.0.0 acceptance evidence.</p><p>'+esc(counts)+' · '+link("requirements.json","Download revision-specific data")+'</p><label>Filter by ID, text, domain, need or source path <input id="req-query" type="search"></label><label>Mapping <select id="req-status"><option value="">All</option><option>CANDIDATE_PARTIAL</option><option>UNMAPPED</option></select></label><p id="req-count" role="status"></p><div id="req-results"></div>'),
      "evidence.html":("Evidence and provider comparison",'<p>Artifacts published here are from this checkout; missing independent provider artifacts are not inferred from workflow names.</p>'+table(["Provider","Evidence on this page","Workflow / guide"],[
      ["Host C","Four oracle-checked recordings" if records else "NOT PUBLISHED",link(doc_url("docs/reference-lab.md"),"Reference lab")],
      *provider_rows ])+provider_detail+'<h2>Actual host logical observations</h2>'+frame_table+'<h2>Recorded artifacts</h2><ul>'+''.join('<li>'+link("evidence/"+s+".json","Host — "+s)+'</li>' for s in records)+''.join('<li>'+link("evidence/native-"+s+".json","Zephyr native_sim — "+s)+'</li>' for s in native_records)+'</ul><p>'+link("evidence-manifest.json","SHA-256 manifest")+'</p>'+docs_list(["docs/provider-inventory.md","docs/combined-provider.md","docs/quality.md","docs/scoped-evidence.md"])),
      "hardware.html":("Hardware compatibility",'<p>Build candidates only. Physical execution NOT RUN; no wiring, calibrated timing or admission implied.</p><label>Filter hardware <input id="hardware-query" type="search"></label><div id="hardware">'+table(["Board","Vendor","ISA","Scope","Physical execution","ELF digest prefix"],hardware_rows)+'</div>'+hardware_detail+run_link+docs_list(["docs/physical-build-candidates.md","docs/native-build-facts.md"])),
      "benchmarks.html":("Benchmarks and evaluation",'<p>Exploratory Linux host-process measurement; includes process startup, git and validation. Not MCU WCET or competitive superiority.</p>'+ (table(["Metric","Observed value"],[[esc(k),esc(metrics[k])] for k in ("repetitions","min_ns","median_ns","p95_nearest_rank_ns","max_observed_ns","misses","executable_file_bytes")])+'<p>'+link("evidence/host-measurement.json","Raw measurements and environment")+'</p>' if metrics else '<p>No measurement published in this build.</p>')+docs_list(["docs/host-measurement.md","docs/evaluation.md"])),
      "documentation.html":("Documentation and API",'<p>All tracked Markdown documents rendered at this revision. '+link("search.html","Search full text")+'</p><h2>Public C API — generated function index</h2>'+api_index+'<p>Single-owner thermal state; monotonic logical milliseconds. A fault latches until reinitialization. See the canonical declaration comments below.</p><h3>Exact header</h3><pre><code>'+esc(header)+'</code></pre><p>'+link(source(rev,"include/zarc/control.h"),"Header source")+'</p><h2>Document library</h2>'+docs_list(paths)),
      "roadmap.html":("Roadmap and open gates",'<p>Current register: '+esc(counts)+'. Independent acceptance remains distinct.</p><h2>Thirty disjoint planning lanes</h2><p>Generated from the canonical register. These are planning partitions, not dispatched agents or accepted requirements.</p>'+lane_table+'<p>'+link('workstreams.json','Download complete lane inventory')+'</p>'+docs_list(["docs/remaining-work.md","docs/workstream-inventory.md","docs/requirements-v2/FREEZE-GATES.md","docs/review-readiness.md"])),
      "research.html":("Research and case studies",'<p>Reference investigations, not independently accepted product claims.</p>'+docs_list(["docs/portal-case-studies.md","docs/demo.md","docs/chrono-controller-loop.md","docs/fmi-reference.md","docs/diagnostic-observation.md","docs/incident-coordination.md","docs/evaluation.md","docs/vss-plant.md"])),
      "releases.html":("Revisions and requirements versions",'<p>Current documentation checkout '+link(REPO+"/commit/"+rev,rev)+'</p><p>'+link(REPO+"/releases","Repository releases")+' · '+link(REPO+"/tags","Immutable tagged history")+'</p>'+snapshot+'<h2>Published 1.1.0 historical documents</h2>'+history_links+docs_list(["requirements/README.md","docs/requirements-v2/REQUIREMENTS-MODEL.md"])),
      "evaluators.html":("Evaluator summaries",'<h2>English</h2><p>ZARC investigates reduction of duplicated automotive integration work through explicit contracts, native execution, reproducible observations and traceable evidence. The current demonstration is a benign thermal reference, not a production vehicle or safety-qualified system. Independent review, physical verification and comparative benefit remain open.</p><section lang="de"><h2>Deutsch</h2><p>ZARC untersucht, wie sich doppelte Integrationsarbeit in der Fahrzeugsoftware durch explizite Schnittstellenverträge, native Ausführung, reproduzierbare Beobachtungen und nachvollziehbare Nachweise reduzieren lässt. Die aktuelle Demonstration ist ein synthetisches thermisches Referenzexperiment, kein Serienfahrzeug und kein sicherheitsqualifiziertes System. Unabhängige Prüfung, physische Verifikation und vergleichender Nutzennachweis stehen noch aus.</p></section>'+docs_list(["docs/evaluation.md","docs/assurance.md"])),
      "search.html":("Full-text search",'<label>Search documents and requirements <input id="search-query" type="search"></label><p id="search-count" role="status"></p><div id="search-results"></div>'),
      "about.html":("About and project domain",'<p>MIT-licensed open engineering foundation. '+link("license.txt","Project license")+' · '+link(doc_url("THIRD_PARTY_NOTICES.md"),"Third-party notices")+'</p><p>A custom domain could improve discoverability but requires owner-approved registration, DNS verification, HTTPS and renewal responsibility. No domain is registered or configured by this build.</p>'+docs_list(["docs/website-domain.md","CONTRIBUTING.md","SECURITY.md","THIRD_PARTY_NOTICES.md"]))}
    for name,(title,body) in pages.items():
        (output/name).write_text(page(title,body,rev),encoding="utf-8")
    h=(output/"index.html").read_text(encoding="utf-8")
    h=h.replace('</head>','<link rel="stylesheet" href="portal.css"></head>').replace('</header>','<div class="wrap">'+navigation()+'</div></header>',1)
    h=h.replace('href="'+REPO+'/blob/main/docs/demo.md"','href="laboratory.html"',1)
    h=h.replace('Recorded 3D view, actual paced C-to-browser observation, finite SSE replay and optional MDF cross-reader comparison.','Recorded 3D view, paced C and Zephyr native observation, finite SSE replay and optional MDF cross-reader comparison.')
    h=h.replace('Synthetic energy, thermal and mechanical plant; narrow FMI and Chrono experiments; COVESA VSS speed mapping.','Synthetic energy, thermal and mechanical plant; narrow FMI and real Chrono/controller closed-loop experiments; COVESA VSS speed mapping.')
    h=h.replace('Seeded host scenarios, ordered observation epochs, process-level workload samples and instrumented coverage.','Seeded host and native scenarios, ordered observation epochs, diagnostic observations and instrumented coverage.')
    for path in paths:
        h=h.replace(REPO+"/blob/main/"+path,doc_url(path))
    h=h.replace('Canonical engineering guides remain in the repository.','Canonical engineering guides are rendered locally from the exact checkout.')
    h=h.replace('<div class="visual-head">','<img class="hero-diagram" src="architecture-illustration.svg" alt="Illustrative vehicle architecture and observation routes, not validated hardware"><div class="visual-head">',1)
    h=h.replace('<div class="visual-foot">','<p class="visual-foot">'+link('architecture.html','Explore resolved zonal allocations')+'</p><div class="visual-foot">')
    h=h.replace(REPO+"/blob/main/",REPO+"/blob/"+rev+"/")
    (output/"index.html").write_text(h,encoding="utf-8")
    sitemap_urls=["https://zarc-labs.github.io/ZARC/"+(" " if name=="index.html" else name).strip() for name in NAV]
    sitemap_urls += ["https://zarc-labs.github.io/ZARC/"+doc_url(path) for path in paths]
    (output/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join("<url><loc>"+esc(u)+"</loc></url>" for u in sitemap_urls)+"</urlset>\n",encoding="utf-8")
    (output/"404.html").write_text(page("Page not found",'<p>Return to '+link("https://zarc-labs.github.io/ZARC/","ZARC home")+' or use the documentation index.</p>',rev),encoding="utf-8")
    # Validate generated local links and actual fragment targets across all HTML pages.
    html_files=list(output.rglob('*.html'))
    parsers={}
    for file in html_files:
        parser=Links();parser.feed(file.read_text(encoding='utf-8'));parsers[file.resolve()]=parser
    for file,parser in parsers.items():
        for href in parser.links:
            u=urlsplit(href)
            if u.scheme or u.netloc:continue
            target=(file.parent/unquote(u.path)).resolve() if u.path else file
            if not target.is_relative_to(output) or not target.exists():raise ValueError(f'generated missing link: {file.name}: {href}')
            if u.fragment and target in parsers and unquote(u.fragment) not in parsers[target].ids:raise ValueError(f'generated missing fragment: {file.name}: {href}')
    total_bytes=sum(f.stat().st_size for f in output.rglob('*') if f.is_file())
    if total_bytes>30_000_000:raise ValueError('public portal size budget exceeded')
    print('Portal package bytes:',total_bytes)
    print("Portal built:",len(paths),"documents,",len(requirements),"requirements,",len(records),"recordings")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=ROOT/"build/pages")
    p.add_argument("--binary",type=Path)
    p.add_argument("--wasm",type=Path)
    p.add_argument("--three",type=Path)
    p.add_argument("--provider-inputs",type=Path)
    p.add_argument("--board-inputs",type=Path)
    a=p.parse_args()
    build(a.output,a.binary,a.wasm,a.three,a.provider_inputs,a.board_inputs)
