# ZARC

ZARC 5.0.0 defines a vendor-neutral way for automotive suppliers and recipients to exchange engineering evidence using their existing tools. The signed release is the requirements baseline for the new implementation.

| Start here | Source |
| --- | --- |
| Read or search the requirements | [Engineering portal](https://zarc-labs.github.io/ZARC/) |
| Inspect the controlled register and approval | [Requirements, clauses and trace](docs/requirements/5.0.0/README.md) |
| Review the 5.0.0 system architecture (draft) | [Architecture package](docs/architecture/5.0.0/README.md) |
| Download the signed release publications | [Requirements 5.0.0 release](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v5.0.0) |
| Prepare the first implementation | [H0 engineering plan](docs/engineering-plan.md) · [H0 detailed design](design/h0/README.md) · [Contributing](CONTRIBUTING.md) |
| Operate the public portal | [Website operations](docs/website.md) |

This active tree begins with the baseline, its verification tools, the public engineering portal, and the draft 5.0.0 architecture package. Application implementation and product acceptance remain `NOT RUN`.

## Verify the workspace

Use a full Git checkout with the published tags, Python 3.10+, and OpenSSH.

```sh
python docs/verify_requirements_5.py --require-approved
python tools/gen_architecture_traceability.py --check
python tools/verify_architecture.py
python tools/build_requirements_site.py --output build/requirements-site
python tools/verify_site.py build/requirements-site
python -m http.server 8760 --bind 127.0.0.1 --directory build/requirements-site
```

Open [the local engineering portal](http://127.0.0.1:8760/).

ZARC is distributed under the [MIT license](LICENSE).
