"""Visual landing page for the frozen requirements and draft architecture."""

from __future__ import annotations

from collections import Counter

from .data import REPO, SCOPES, TAG, Site
from .layout import e, page, status_tags


# This is an explanatory schematic, not a normative deployment or wiring diagram.
VEHICLE = """
<svg class="auto-vehicle" viewBox="0 0 640 346" role="img" aria-labelledby="car-title car-desc">
  <title id="car-title">Illustrative zonal automotive reference topology</title>
  <desc id="car-desc">Top view of a conceptual vehicle. Two zone controllers connect through a gateway. A selected high-performance host connects through a trusted broker; the vehicle remains responsible for product safety and security. This is a draft deployment example, not a real vehicle or live telemetry.</desc>
  <defs>
    <pattern id="car-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#24384b" stroke-width=".7"/></pattern>
    <linearGradient id="car-shell" x1="0" x2="1"><stop stop-color="#153a4c"/><stop offset=".52" stop-color="#112736"/><stop offset="1" stop-color="#173d4a"/></linearGradient>
  </defs>
  <rect x="1" y="1" width="638" height="344" rx="18" fill="#091522" stroke="#314458"/>
  <rect x="14" y="14" width="612" height="318" rx="12" fill="url(#car-grid)" opacity=".75"/>
  <g fill="#25394b" stroke="#53677a" stroke-width="1.5">
    <rect x="116" y="68" width="80" height="30" rx="9"/><rect x="116" y="248" width="80" height="30" rx="9"/>
    <rect x="444" y="68" width="80" height="30" rx="9"/><rect x="444" y="248" width="80" height="30" rx="9"/>
  </g>
  <path d="M88 173 Q87 110 126 95 L216 80 Q245 64 294 64 H353 Q401 64 431 80 L523 95 Q554 111 555 173 Q554 235 523 251 L431 266 Q401 282 353 282 H294 Q245 282 216 266 L126 251 Q87 236 88 173Z" fill="url(#car-shell)" stroke="#77b5c8" stroke-width="2.3"/>
  <path d="M216 91 199 126V220L216 255M431 91 448 126V220L431 255M253 86H394L415 118H233ZM253 260H394L415 228H233Z" fill="none" stroke="#45667a" stroke-width="1.5"/>
  <path d="M105 126 127 111 161 108M105 220 127 235 161 238M540 126 519 111 485 108M540 220 519 235 485 238" fill="none" stroke="#bceff2" stroke-width="4" stroke-linecap="round"/>
  <g fill="none" stroke="#5fe4df" stroke-width="2.5" stroke-linejoin="round"><path d="M182 173H265M375 173H458"/><path d="M320 148V119" stroke-dasharray="5 5"/></g>
  <g fill="#5fe4df"><circle cx="182" cy="173" r="4"/><circle cx="265" cy="173" r="4"/><circle cx="375" cy="173" r="4"/><circle cx="458" cy="173" r="4"/></g>
  <g fill="#0c1b2b" stroke="#5fe4df" stroke-width="1.5">
    <rect x="120" y="144" width="100" height="58" rx="9"/><rect x="420" y="144" width="100" height="58" rx="9"/>
    <rect x="265" y="148" width="110" height="50" rx="9"/>
  </g>
  <g fill="#e9f9ff" font-family="system-ui,sans-serif" font-size="15" font-weight="650" text-anchor="middle">
    <text x="170" y="167">ZONE A</text><text x="470" y="167">ZONE B</text><text x="320" y="179">GATEWAY</text>
  </g>
  <g fill="#a2c6d9" font-family="system-ui,sans-serif" font-size="12" text-anchor="middle"><text x="170" y="185">RT core</text><text x="470" y="185">RT core</text></g>
  <rect x="250" y="84" width="140" height="35" rx="7" fill="#1e2939" stroke="#ffbf69"/>
  <text x="320" y="106" fill="#ffda9d" font-family="system-ui,sans-serif" font-size="12" font-weight="650" text-anchor="middle">Optional host / broker</text>
  <g fill="#a2c6d9" font-family="system-ui,sans-serif" font-size="11.5" text-anchor="middle"><text x="320" y="225">SELECTED VEHICLE NETWORK BINDINGS</text><text x="320" y="242">CAN / Ethernet · illustrative topology</text></g>
  <g font-family="system-ui,sans-serif" font-size="11" fill="#c1d9e7"><text x="26" y="39">P-ZONAL / P-HPC · CONCEPT</text><text x="614" y="39" text-anchor="end">NOT LIVE</text><text x="320" y="316" text-anchor="middle">Product owns vehicle-level safety and security decisions</text></g>
</svg>"""


def automotive_home(site: Site) -> str:
    counts = site.counts
    scopes = Counter(row["Scope"] for row in site.requirements)
    stages = "".join(
        f'<li><span class="auto-code">{e(code)}</span><strong>{e(SCOPES[code][0])}</strong>'
        f'<span>{scopes[code]} requirements</span></li>'
        for code in SCOPES
    )
    body = f"""
<section class="auto-hero" id="position">
  <div class="wrap auto-hero-grid">
    <div>
      <p class="auto-eyebrow"><span aria-hidden="true"></span> ZARC / 5.0.0 / MIT OPEN SOURCE</p>
      <h1>One engineering language.<br><em>Across the vehicle.</em></h1>
      <p class="auto-lead">Vendor-neutral engineering interoperability and verifiable evidence for software-defined vehicles. Keep native tools, exchange scoped evidence and evaluate selected embedded platforms through explicit contracts.</p>
      <div class="status-row">{status_tags(site)}</div>
      <div class="actions"><a class="auto-primary" href="architecture.html">Explore the architecture</a><a class="auto-secondary" href="requirements.html">Read the requirements</a></div>
      <p class="auto-caption">First increment: local, read-only H0 preflight. No vehicle control or hosted account is needed.</p>
    </div>
    <figure class="auto-figure">
      {VEHICLE}
      <figcaption>Illustrative selected deployment, not an implemented vehicle. <a href="architecture.html#views">Controlled architecture views</a></figcaption>
    </figure>
  </div>
</section>
<section class="wrap auto-metrics" aria-label="Baseline and draft architecture counts">
  <div><strong>{counts['requirements']}</strong><span>approved requirements</span></div>
  <div><strong>{counts['clauses']}</strong><span>scoped clauses</span></div>
  <div><strong>{counts['components']}</strong><span>draft components</span></div>
  <div><strong>{counts['views']}</strong><span>draft views</span></div>
</section>
<section class="wrap auto-section" id="why">
  <div class="auto-section-heading"><p class="kicker">01 / Engineering exchange · H0 + H1</p><h2>Keep the tools. Connect the evidence.</h2><p>Authority stays with the original owner. The recipient checks the package independently and owns its acceptance decision.</p></div>
  <ol class="auto-flow" aria-label="Conceptual engineering exchange">
    <li><span class="auto-code">01 / INPUT</span><strong>Supplier tools</strong><small>Authorized native export</small></li>
    <li><span class="auto-code">02 / H0</span><strong>Read-only adapter</strong><small>Mapping, validation, provenance</small></li>
    <li><span class="auto-code">03 / H0</span><strong>Scoped package</strong><small>Identity, digests, configuration, limits</small></li>
    <li><span class="auto-code">04 / H1</span><strong>Recipient verification</strong><small>Independent check and decision</small></li>
  </ol>
  <div class="auto-note"><strong>Offline by design for H0.</strong> The local synthetic fixture neither needs an embedded runtime nor satisfies independent H1 acceptance. <a href="start.html">Start with the workflow</a></div>
</section>
<section class="auto-architecture" id="architecture-overview">
  <div class="wrap auto-section">
    <div class="auto-section-heading"><p class="kicker">02 / System architecture · DRAFT</p><h2>From the engineering desk to the ECU.</h2><p>Two distinct parts of the specification and reference architecture, with a shared contract and evidence model. The embedded path is separately gated.</p></div>
    <div class="auto-system">
      <article class="auto-panel">
        <p class="auto-code">H0 / H1 / D · OFFLINE ENGINEERING</p><h3>Specification &amp; exchange</h3>
        <div class="auto-layer"><b>Native tool adapters</b><span>Read-only import / explicit semantic loss</span></div>
        <div class="auto-layer"><b>Schema &amp; profile catalog</b><span>Versioned typed contracts / conformance fixtures</span></div>
        <div class="auto-layer"><b>Evidence exchange &amp; verification</b><span>Scoped packages / provenance / independent check</span></div>
      </article>
      <article class="auto-panel">
        <p class="auto-code">LAB / P · EMBEDDED REFERENCE</p><h3>Contract-centric runtime</h3>
        <div class="auto-layer"><b>Portable application &amp; lifecycle services</b><span>Typed intent / manifest admission / resource ownership</span></div>
        <div class="auto-layer"><b>Contract runtime &amp; transport abstraction</b><span>Versioning / timing / evidence recorder / selected bindings</span></div>
        <div class="auto-layer"><b>Native Zephyr kernel &amp; drivers</b><span>Scheduling / partitions / clock / board support</span></div>
        <div class="auto-layer"><b>MCU / SoC / reference platform kit</b><span>Single MCU baseline; other configurations require admission</span></div>
      </article>
    </div>
    <div class="auto-bridge"><span class="auto-code">SHARED ASSURANCE MODEL</span><strong>Versioned contracts · traceability · reproducible evidence · explicit configuration identity</strong><span>No runtime dependency for H0; no automatic transfer of acceptance.</span></div>
    <div class="auto-profile-heading" id="ecosystem"><h3>Selected deployment profiles</h3><span>Optional · separately admitted and verified</span></div>
    <div class="auto-profile-grid">
      <div><b>Network &amp; zones</b><span>CAN/CAN FD, Ethernet, zonal gateways and selected peer bindings</span></div>
      <div><b>Host &amp; HPC</b><span>Trusted broker, hypervisor isolation and selected host integrations</span></div>
      <div><b>Simulation &amp; digital twin</b><span>SIL/HIL, virtual providers and separately labelled physical results</span></div>
      <div><b>Safety &amp; security</b><span>Allocated mechanisms, identity, authorization and evidence boundaries</span></div>
      <div><b>Update &amp; diagnostics</b><span>Verified admission, health, fault records and bounded recovery</span></div>
      <div><b>Bounded AI</b><span>Model registry and policy-gated proposals; no direct physical authority</span></div>
    </div>
    <p class="auto-note">Product authority, native tool licences and independent acceptance remain outside ZARC. No new operating system or vehicle certification claim. <a href="architecture.html#architecture-explorer">Explore detailed architecture</a> · <a href="architecture-software.html">Software architecture</a> · <a href="architecture-hardware.html">Vehicle and hardware</a></p>
  </div>
</section>
<section class="wrap auto-section" id="journey">
  <div class="auto-section-heading"><p class="kicker">03 / Scope progression</p><h2>From local preflight to independently assessed scope.</h2><p>Every requirement belongs to a declared scope; deployment and portfolio claims need their own evidence.</p></div>
  <ol class="auto-stages">{stages}</ol>
  <p class="auto-note">Requirements are internally approved. Architecture remains draft; implementation is not started. Verification: {counts['evidence_run']} of {counts['requirements']} RUN. Independent acceptance: NOT RUN. <a href="prototype.html">First raw prototype plan</a> · <a href="roadmap.html">Read the gates</a> · <a href="transparency.html">Check the claim ledger</a></p>
</section>
<section class="wrap auto-section auto-library" id="inspect">
  <div class="auto-section-heading"><p class="kicker">04 / Engineering library</p><h2>Inspect the source of truth.</h2></div>
  <div class="auto-profile-grid">
    <a href="requirements.html"><b>Requirements ↗</b><span>{counts['requirements']} searchable records with acceptance criteria</span></a>
    <a href="architecture.html"><b>Architecture ↗</b><span>{counts['capabilities']} capabilities · {counts['interfaces']} interfaces · {counts['views']} views</span></a>
    <a href="decisions.html"><b>Decisions ↗</b><span>{counts['adrs']} draft architecture decision records</span></a>
    <a href="{REPO}/releases/tag/{TAG}"><b>Signed release ↗</b><span>Frozen requirements publications and checksums</span></a>
    <a href="documentation.html"><b>Technical library ↗</b><span>Registers, source documents and verification tools</span></a>
    <a href="participate.html" id="participate"><b>Contribute ↗</b><span>Review, challenge and propose controlled changes</span></a>
  </div>
</section>
"""
    return page(
        site,
        title="Automotive engineering interoperability",
        description="ZARC 5.0.0: automotive engineering exchange, typed contracts and the draft embedded reference architecture. Internal requirements approved; acceptance NOT RUN.",
        path="",
        body=body,
        nav="home",
        alt_path="de/index.html",
        body_class="automotive-home",
    )
