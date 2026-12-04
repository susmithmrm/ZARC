# ZARC

ZARC 5.0.0 defines a vendor-neutral way for automotive suppliers and recipients to exchange engineering evidence using their existing tools. The signed release is the requirements baseline for the new implementation.

| Start here | Source |
| --- | --- |
| Read or search the requirements | [Requirements portal](https://zarc-labs.github.io/ZARC/) |
| Inspect the controlled register and approval | [Requirements, clauses and trace](docs/requirements/5.0.0/README.md) |
| Download the signed release publications | [Requirements 5.0.0 release](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v5.0.0) |
| Prepare the first implementation | [H0 engineering plan](docs/engineering-plan.md) · [Contributing](CONTRIBUTING.md) |

This active tree begins with the baseline, its verification tool, and the requirements portal. Application implementation and product acceptance remain `NOT RUN`.

## Verify the workspace

Use a full Git checkout with the published tags, Python 3.10+, and OpenSSH.

```sh
python docs/verify_requirements_5.py --require-approved
python tools/build_requirements_site.py --output build/requirements-site
python -m http.server 8760 --bind 127.0.0.1 --directory build/requirements-site
```

Open [the local requirements portal](http://127.0.0.1:8760/).

The [prior implementation tree](https://github.com/zarc-labs/ZARC/tree/3fda58e488a9d8a1a8d0e7a99bfb3946b0339213) is available in Git history. ZARC is distributed under the [MIT license](LICENSE).
