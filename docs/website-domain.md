<!-- SPDX-License-Identifier: MIT -->
# Dedicated website domain decision

Status: evaluated; no purchase, DNS change or custom domain configured.

The current public documentation URL is https://zarc-labs.github.io/ZARC/. Keep it operational until a project owner approves a domain and verifies its ownership, renewal and organizational account access.

| Option | Advantages | Open decision |
| --- | --- | --- |
| Existing GitHub Pages project URL | No separate registration or renewal; repository identity is visible | Longer URL |
| zarc-labs.org (candidate) | Community-oriented identity and project name | Availability, naming rights, price and ownership not checked |
| zarc-labs.dev (candidate) | Developer-oriented identity | Availability, naming rights, renewal price and mandatory HTTPS operation |
| docs subdomain of a future organization-owned domain | Separates documentation from other project services | Requires an approved parent domain and managed DNS |

Choose a project-owned domain, not an individual contributor's account. Verify legal and naming rights, actual availability and total recurring cost before registration; these are not confirmed offers.

## Publication checklist

1. Obtain owner approval and register through an organization-controlled account; enable multi-factor authentication and renewal reminders.
2. Follow GitHub's [domain verification instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages) and retain the ownership TXT record.
3. Configure the custom domain and DNS using [GitHub's instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site); avoid wildcard DNS.
4. Verify [HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https), redirect behavior, relative assets, search, WebAssembly and versioned links.
5. Keep the existing repository URL documented, confirm renewal responsibility and maintain rollback instructions.
6. Keep this site informational and open-source documentation oriented; a commercial service requires separately evaluated hosting. Respect [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

The static generator uses relative paths so both the current project subpath and a future custom domain can work. No live simulation backend, account collection or payment processing is hosted on Pages.
