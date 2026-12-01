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
