# Website operations

The public portal at <https://zarc-labs.github.io/ZARC/> is a deterministic static site generated from the controlled registers. It has no server-side runtime, external fonts, analytics, trackers or third-party scripts.

## Authority

The active requirements revision under `docs/requirements/5.0.0/` governs every requirement, clause, need and verification identity published by the portal. The draft architecture under `docs/architecture/5.0.0/` supplies capability, component, interface, view, ADR and risk content. Generated pages must not be edited by hand.

The build refuses to run unless:

- `docs/verify_requirements_5.py` passes;
- an approved revision matches its published tag; a pending revision is displayed as pending;
- the register contains the expected 380 requirements and 46 clauses;
- architecture allocation covers the register exactly, and the expected views, ADRs and risks are present.

## Build

Use a full checkout with the published tags and Python 3.10+.

```sh
python tools/build_requirements_site.py --output build/requirements-site
python tools/verify_site.py build/requirements-site
python -m http.server 8760 --bind 127.0.0.1 --directory build/requirements-site
```

The output directory must be empty. The build contains no clock value; the same commit and registers produce the same pages.

## Generator layout

| Path | Purpose |
| --- | --- |
| `tools/build_requirements_site.py` | CLI; verifies the baseline, then delegates to the generator |
| `tools/website/data.py` | Reads registers and architecture files; asserts catalog invariants |
| `tools/website/layout.py` | Page shell, navigation, metadata, footer, shared components |
| `tools/website/overview_pages.py` | Home, audience start, industry, ecosystem, evolution, roadmap, requirements, needs, clauses, glossary |
| `tools/website/architecture_pages.py` | Architecture, decisions, conceptual demonstration, transparency |
| `tools/website/project_pages.py` | Commercial, partners, participate, documentation, design, QA, release, German, 404 |
| `tools/website/build.py` | Orchestrates pages, record pages, downloads, views, sitemap and assets |
| `tools/verify_site.py` | Link, anchor, identifier, metadata, sitemap and claim checks |
| `website/style.css` | Design tokens, themes, components, responsive and print styles |
| `website/app.js` | Theme, navigation, filters, demonstration stepper and diagram zoom |

One HTML page is generated per requirement at `requirements/<ID>.html`. The explorer at `requirements.html` remains a single searchable page.

## Adding or changing content

1. Requirement and clause text is never edited in the generator. An approved amendment is a new immutable baseline and a corresponding change to the generated views.
2. Architecture content is read from the draft package. Regenerate rendered views with Mermaid before building; the Mermaid source remains normative.
3. Narrative pages may be edited in the page modules under `tools/website/`. Keep statements consistent with the project status: requirements approval is pending; architecture is draft; candidate implementation exists; product acceptance has not run; no sponsor is confirmed.
4. Cite external context with a publisher, title, date and URL from `data.py`. Never imply that a cited organisation endorses ZARC.
5. Do not add external scripts, fonts, images or analytics. Prefer inline SVG and system fonts.

## Publishing

`.github/workflows/pages.yml` builds and verifies on every push to `main`, then deploys the artifact only when the triggering commit is still the head of `main`. Pull requests run the same build and verifier in `.github/workflows/verify.yml` without deploying. They also run `.github/workflows/terminology-check.yml`.

## Checks

`tools/verify_site.py` verifies:

- internal links and fragment anchors resolve;
- identifiers are unique on every page;
- language, title, description, canonical URL and content security policy are present;
- exactly one main heading and one main landmark exist; a skip link is available;
- images have alternatives and form controls have labels;
- the sitemap lists every page except the 404 page;
- the generated requirement page count matches the register;
- forbidden unfinished markers or positive certification, production-readiness and guaranteed-benefit claims are absent.

The verifier does not fetch external links, run a full WCAG audit, test a browser matrix or replace independent human review. State those limits when reporting a release.

## Claim discipline

Every public page must remain consistent with `transparency.html`. In particular:

- "Approved" refers to the signed internal requirements-only baseline, not product acceptance.
- Architecture decisions are accepted in a draft package; merge is not approval.
- Evidence plans are not results. The register contains no executed evidence.
- Commercial figures are hypotheses with tests and falsifiers.
- No organisation is listed as a sponsor or partner without recorded publication authorisation.

## Executive automotive experience

The English landing page is rebuilt in `tools/website/overview.py` with independent local `website/executive.css` and `website/executive.js` assets. The six public navigation sections summarize the proposition, complete stack, all 21 draft deployment profiles, future mobility, hypothetical economics and evidence gates. Profile identifiers are checked against ARC-030 on each build. Existing engineering deep links and the German summary remain generated for compatibility; the executive navigation links directly to the repository for detailed engineering. The original vector vehicle and its selectable topology and optional ZARC overlay are conceptual, not live telemetry. Motion can be paused and respects reduced-motion preferences. The scenario calculator uses user-supplied assumptions, not pilot results. Offline H0/H1 and embedded LAB/P remain separate. No approved requirements or architecture artefacts are modified.

## Architecture atlas

`tools/website/architecture_sections.py` supplies ten architecture reading routes. The index retains existing anchors and all 24 controlled views. The component and interface explorers render the controlled registers, link to requirement records and each other, and remain readable without JavaScript. Explanatory HTML diagrams summarize the draft only; Mermaid sources and registers retain authority. The architecture route list is shared with the builder and sitemap. No new product or approval claims are introduced.

## Prototype plan

`prototype.html` is generated by `tools/website/prototype_plan.py`. It captures the proposed DD-001–010 design work, H0 scope and cases, conditional LAB experiments, candidate hardware, proposed source layout and illustrative schedule. The H0 requirement table is generated from the active register. The page links from the main navigation, overview, roadmap and architecture atlas. It is not a design approval, purchase authorization, implementation or acceptance record.

## Visual experience center

The public landing page includes an original procedural three-dimensional concept vehicle in a local Canvas 2D projection, with rotation, zoom, cutaway and topology controls. The existing SVG is the no-script fallback. It is not a CAD model, a physical vehicle, or live telemetry. The visual profile navigator renders all controlled catalogue identities; expandable details preserve profile boundaries. The cost waterfall derives from editable assumptions; it is not measured benefit. The lifecycle ribbon and stacked panels summarize the architecture, not a new normative view. Local assets are required and no external rendering library is used.
