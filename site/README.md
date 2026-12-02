<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Public documentation website

Build from a complete Git checkout with Python 3.10+:

```sh
python tools/build_pages.py --output build/pages
python -m http.server 8760 --bind 127.0.0.1 --directory build/pages
```

Open http://127.0.0.1:8760. The static site derives requirement counts and mapping percentage from the current register, records the checkout revision, and validates site assets, fragments and ordinary tracked Markdown repository links. Historical pinned-commit and external URLs are not fetched. Markdown reference-style links and fragment semantics are outside this lightweight checker.

The public page has no third-party runtime scripts or remote images; it does not run controller experiments. Its canonical documentation is linked from the documentation section.

## Browser verification

With Node.js and the existing pinned Playwright dependency in lab/twin, run the site smoke test against the local server:

```sh
cd lab/twin
npm install --ignore-scripts --no-audit --no-fund
npx playwright install chromium
node pages-test.js
```

The test checks three viewport sizes, horizontal overflow, generated counts, keyboard skip navigation, section navigation and external resource requests. Full-page screenshots are saved to build/pages-preview. Review screenshots for design details; automated checks are not a complete accessibility assessment.

## Publication

In repository Settings > Pages, choose GitHub Actions as the publishing source. The Documentation and GitHub Pages workflow builds and checks pull requests and publishes only from main, after the browser smoke test. The repository owner must enable Pages if it is not configured. A successful build or browser test is not confirmation of successful deployment.
