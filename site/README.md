<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Public website

Build from a complete checkout with Python 3.10+:

    python tools/build_pages.py --output build/pages
    python -m http.server 8760 --bind 127.0.0.1 --directory build/pages

Open http://127.0.0.1:8760. The build derives requirement counts from the current implementation CSV and validates local assets, fragments and repository-file links. The site contains no third-party scripts or remote images; it does not run the reference experiments.

In repository Settings > Pages, choose GitHub Actions as the publishing source. The Documentation and GitHub Pages workflow validates pull requests and publishes only from main. The repository owner must enable Pages if it is not configured. A successful build is not confirmation of successful deployment.
