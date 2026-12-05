# ZARC

ZARC 5.0.0 defines a vendor-neutral way for automotive suppliers and recipients to exchange engineering evidence using their existing tools. The active requirements terminology revision is pending approval; the previous signed release is a historical record.

| Start here | Source |
| --- | --- |
| Read or search the requirements | [Engineering portal](https://zarc-labs.github.io/ZARC/) |
| Inspect the controlled register and approval | [Requirements, clauses and trace](docs/requirements/5.0.0/README.md) |
| Review the 5.0.0 system architecture (draft) | [Architecture package](docs/architecture/5.0.0/README.md) |
| Download the historical signed release publications | [Requirements 5.0.0 release](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v5.0.0) |
| Review implementation and design | [H0 engineering plan](docs/overview/development-plan.md) · [H0 detailed design](docs/design/local-engineering/README.md) · [Contributing](CONTRIBUTING.md) |
| Run candidate virtual tests | [Renode verification](simulation/renode/README.md) |
| Operate the public portal | [Website operations](docs/guides/website-guide.md) |

This active tree contains the active requirements, draft architecture, H0 synthetic host prototype and candidate Renode virtual verification fixtures. Their integration into main is for development, not independent architecture approval, physical validation or requirement acceptance. Product acceptance remains `NOT RUN` and conformance C0. See the [integration status](docs/verification/integration-status.md).

## Engineering standards

All tracked content must follow the [terminology standard](docs/standards/terminology.md), [naming conventions](docs/standards/naming-conventions.md) and [glossary](docs/glossary.md). The repository-wide migration is in progress; the audit records unresolved review items.

## Verify the workspace

Use a full Git checkout with the published tags, Python 3.10+, and OpenSSH. Install the local Python package with `python -m pip install -e .` before running the engineering workflows.

```sh
python docs/verify_requirements_5.py
python tools/gen_architecture_traceability.py --check
python tools/verify_architecture.py
python tools/check_terminology.py --enforce
python tools/build_requirements_site.py --output build/requirements-site
python tools/verify_site.py build/requirements-site
python -m http.server 8760 --bind 127.0.0.1 --directory build/requirements-site
```

Open [the local engineering portal](http://127.0.0.1:8760/).

The terminology audit scans the active requirements, Word and PDF publications as well as all other tracked files. Install Poppler (`pdftotext`) locally before running the audit. No signed or unsigned file is exempt from terminology review.

ZARC is distributed under the [MIT license](LICENSE).
