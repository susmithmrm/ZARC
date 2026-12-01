# GitHub Pages publication guide

The public site presents the intended ZARC architecture, partner integration and verification plan. Only `site/` is published. The sedan visualization is illustrative and read-only; candidate configuration records are not physical support or completed implementation evidence.

## Public navigation

| Page | Purpose |
|---|---|
| [Home](https://zarc-labs.github.io/ZARC/) | Project overview and maturity |
| [Vehicle architecture](https://zarc-labs.github.io/ZARC/modern-architecture.html) | Illustrative vehicle topology and responsibilities |
| [Partner guide](https://zarc-labs.github.io/ZARC/platform-adoption.html) | Candidate configurations and integration paths |
| [Prototype](https://zarc-labs.github.io/ZARC/prototype.html) | Proposed demonstrator, equipment and requirements |
| [Partnerships](https://zarc-labs.github.io/ZARC/partnerships.html) | Support pathways, publication policy, integration report templates and approved acknowledgments |

## Local preview

Preview the static site with:

```sh
python -m http.server --directory site 8000
```

Open http://localhost:8000. GitHub Actions is the publishing source. Validate local HTML links, SVG XML and renderer behavior before deployment. Keep private customer information out of the public site. The authoritative requirements are in [Z12](../architecture/12-Requirements-Verification.csv).

## Verification before publication

From the repository root, run the publication checks and renderer fixtures with Python and Node.js:

```sh
python docs/verify_publication.py --renderers
```

Public pages must present the same count, scope and design phase as the canonical register. Validate the diagram atlas, links and exact configuration maturity labels; candidate target manifests are not accepted support evidence. The minimum local observation contract is distinct from an optional networked dashboard. Never publish private product allocations or claim a supported feature from its intended design.

## Publication licensing and rendering

The public artifact includes `site/LICENSE`, `site/NOTICE.txt` and the untouched Three.js license. HTML author metadata and current project ownership identify Drisya Chandrika Surendran; copyright notices remain separate; original SVG artwork has SPDX metadata. Validate static links and anchors, XML, JavaScript syntax, renderer fixtures and responsive browser captures. Local telemetry requires an explicitly operated localhost bridge; simulated samples are not vehicle evidence. Browser screenshots, when generated, are CI artifacts rather than committed historical records.

## Interactive modern sedan

The public architecture page has one interactive SVG sedan with 44 selectable reference components. Rotate and zoom the model, switch between top, side and cabin views, or filter the network layers. The view illustrates the ZARC companion, zones, integrated island, smart edge, central compute and independent vehicle ECUs. Network lines show connection categories.

The publication verification plan checks JavaScript syntax and renderer controls. The Pages workflow captures desktop and mobile browser views.

### Candidate engineering studio observations

The existing original SVG model supports wireframe, exploded presentation and fullscreen in addition to the 44-component topology. Simulation mode uses explicitly synthetic browser values. Replay accepts a single recorded JSON snapshot; it is not live or a timeline. External mode polls the read-only local bridge every 500 ms. A producer can atomically replace an explicitly selected local snapshot file and the bridge can expose it using `--signal-file PATH` alongside the existing controller arguments. It remains bound to loopback with existing origin restrictions. The candidate envelope is `{"schema":2,"provenance":"external_bench_observation","channels":[{"id":"BENCH-021","unit":"state","value":1,"quality":"VALID","captured_at_ms":0,"source":"example fixture"}]}`. The example timestamp is intentionally stale. For fresh observations use the actual capture epoch milliseconds. IDs, units and ranges use the existing 50-channel fixture catalogue. At most 50 unique channels and 64 KiB are accepted; unknown, stale, future-dated, faulted and invalid values do not produce live overlays. Replay is explicitly historical. Producer identity is declared, not independently authenticated. Physical device mapping, source clocks, actual hardware and authorized vehicle integration are not admitted by this UI change. No write or actuator path is added.

The studio also supports a manual synthetic signal editor, a simulated link/health failure, bounded recent-sample trend, and historical frame playback. A recording may be a schema-2 snapshot or a schema-3 envelope with `provenance: "recorded_bench_observations"` and up to 120 schema-2 `frames` (maximum file size 1 MiB); playback advances at the visualization cadence, not original capture intervals. The bridge can run with only `--signal-file`, without a desktop simulator. The public view remains read-only. Link pulses are explicitly schematic, not measured network traffic; wheel pulse counts are not inferred vehicle speed. No physical control or operational vehicle integration is added.

The native WebGL candidate surface renders the same original procedural geometry as the SVG fallback with perspective/orthographic camera and shared component projection. The SVG layer retains accessible interaction, labels and overlays. GPU context failure or loss falls back to SVG; no third-party CAD, remote asset or photorealistic claim. Pan, search and filter controls are available. Visual fidelity and GPU performance still require actual desktop and mobile browser validation.

External observation mode requires an explicit Connect action, and changing mode or endpoint disconnects it. The signal list identifies missing, stale, future-dated, faulted and unknown observations separately; only valid values appear in the model. For local testing, serve the repository's `site` directory at loopback port 8000 and start the bridge with the explicit `--signal-file` and `--allow-origin http://127.0.0.1:8000` options. Use an admitted producer and avoid confidential vehicle data; the public site does not authenticate physical producers or authorize vehicle access.

The placement selector emphasizes the four scenarios in Z18 and a planned bench grouping. This is not a generated/admitted system graph or a measured topology. Selecting components exposes explicitly conceptual related bench observations and allows selecting their trend. Keyboard arrows and plus/minus supplement pointer orbit and zoom. Browser interaction checks are included in the existing responsive design CI step.

Synthetic scenarios include automatic demonstration, parking, rain/thermal comfort, body/lighting and failure. Synthetic wheel spoke motion uses an explicitly illustrative 48 pulses per revolution; external Hall pulse counts remain counts without calibrated mapping. The cooling-fan spinning indicator is illustrative rather than frame-accurate RPM motion. Solid exterior, transparent and wireframe modes use original procedural geometry; no OEM CAD or photorealistic claim. GPU submission and context-loss fallback are covered by a mocked renderer fixture, not graphics-driver validation.

External observation recording is opt-in, local-only and limited to 120 distinct snapshots and about 1 MiB. Save creates a local schema-3 replay file, preserving producer-declared timestamps and quality; no remote upload or physical command path is added. Design CI additionally launches the actual loopback Python bridge and a real Chrome session with a synthetic producer fixture to check opt-in connection, changing/stale/fault/missing observations, bounded recording, disconnection and historical replay. This checks integration with a synthetic fixture, not physical target admission. Avoid including private vehicle/customer data in recordings.

### Original high-detail studio vehicle

The studio exterior is an original parametric visualization mesh, with bounded smooth longitudinal interpolation, sampled cross sections, approximate wheel-arch relief, rounded tire profiles, alloy rims, separate glass/roof/trim and original lamp geometry. WebGL adds smooth normals, depth-tested opaque surfaces, sorted translucent surfaces, procedural studio reflections, material-specific shading and selectable paint/lighting. Its three draw groups are opaque, transparent and optional mesh edges. SVG remains an interaction and fallback surface; studio exterior hides topology/observation overlays until the operator returns to an engineering view. The OBJ export is a neutral triangulated nominal-metre visualization mesh, not a watertight B-rep, STEP, GD&T model, actual manufacturer geometry, or a validated manufacturing design. It contains no customer or measured vehicle data. All proportions are illustrative. No new dependencies, remote textures, manufacturer assets or paid assets are used. Exact browser screenshots, performance, surface quality and OEM CAD dimensional validation remain separate evidence gates.\nThe exported mesh includes per-vertex normals. The renderer regression checks finite coordinates, unit normals, valid face references and nondegenerate triangles; the current nominal scene has 22,264 face-local vertices and 11,252 triangles, not a joined solid. Browser CI now checks the exterior-mode toggle, paint/lighting selection, bounded OBJ export and restoration of engineering overlays. No photorealism rating or CAD tolerance acceptance is claimed.
