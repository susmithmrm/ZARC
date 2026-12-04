# DD-008 — Development environment and build specification

Status: Draft.

## 1. Host and runtime

| Item | Requirement |
| --- | --- |
| Python | 3.10 or newer (CI uses 3.12); CPython |
| Runtime dependencies | none beyond the standard library |
| Development dependencies | none; `unittest` is the test framework |
| Operating systems | Candidate Windows, Linux or macOS; Ubuntu CI feasibility evidence on PR #316; supported-host qualification remains open |
| Network | not required; external network isolation required for qualification |

No package manager, virtual environment or lock file is required. `pip install` is not
part of the workflow.

## 2. Repository layout used by H0

| Path | Content |
| --- | --- |
| `engineering/h0/` | prototype engines and CLI |
| `schemas/h0/` | versioned JSON schemas and `registry.json` |
| `fixtures/h0/` | synthetic workspace, cases, independent oracle |
| `tests/h0/` | unit and integration tests |
| `design/h0/` | DD-001..DD-010 |
| `verification/h0/` | verification procedure and status |
| `build/h0/` | generated evidence (git-ignored) |

Directories are created only when they hold work. No empty placeholder directories are
committed. The prototype does not import or modify `site/`, `docs/` or `tools/`.

## 3. Commands

```sh
# full test suite
python -m unittest discover -s tests/h0 -t . -v

# single module
python -m unittest tests.h0.test_package -v

# end-to-end demonstration (writes build/h0)
python -m engineering.h0 demo

# individual stages
python -m engineering.h0 validate
python -m engineering.h0 inspect
python -m engineering.h0 trace --strict
python -m engineering.h0 impact --case fixtures/h0/cases/H0-03.json
python -m engineering.h0 view --role internal-review --role supplier-export
python -m engineering.h0 mutate
python -m engineering.h0 package --out build/h0/package
python -m engineering.h0 verify-package --package build/h0/package
```

`python -m engineering.h0 --version` prints `0.1.0`.

## 4. Continuous integration

The proposed workflow `.github/workflows/verify-h0.yml` (implemented on PR #316, not this design-only tree) runs on pull requests that touch
`engineering/**`, `schemas/**`, `fixtures/**`, `tests/**`, `design/**`,
`verification/**` or the workflow itself, and on manual dispatch.

Steps:

1. check out the repository;
2. set up Python 3.12;
3. run the H0 test suite;
4. run the demo with a fixed `--created` timestamp;
5. run `verify-package` on the generated package;
6. run `validate` on the fixture workspace;
7. upload `build/h0/report.md`, `build/h0/execution-record.json` and the package
   manifest as workflow artifacts.

The workflow uses `permissions: contents: read`, a pinned action commit, and no
credentials persist on checkout.

## 5. Quality gates

| Gate | Rule |
| --- | --- |
| Tests | all tests pass |
| Demo | `Overall: PASS` |
| Package | `verify-package` returns `PASS` |
| Validation | `validate` returns `PASS` |
| Trace | `trace` returns `PASS`; `--strict` is expected to fail while closure is `BLOCKED` and must not be used as a release gate |
| Scope | no change outside H0 paths, except the workflow and REUSE annotation |
| Licensing | every new path covered by `REUSE.toml` |

## 6. Licensing and provenance

Repository code and documentation are MIT. H0 adds no third-party code. `REUSE.toml`
is extended with aggregate annotations for `design/**`, `engineering/**`, `schemas/**`,
`fixtures/**`, `tests/**` and `verification/**` so every file has an SPDX expression.

The exchange package records `dependencies: "Python standard library only; no hosted
account or network service."` in its exit record.

## 7. Determinism and reproducibility

- Canonical JSON with sorted keys; no locale-dependent formatting.
- Package README contains no absolute paths.
- `--created` pins the timestamp for reproducible package identity in CI.
- Tests create temporary directories and remove them in teardown.
- The demo never modifies `fixtures/h0/`; negative stimuli run on copies.

## 8. Failure handling in CI

- A failing test fails the job.
- A demo failure uploads the partial report before failing so the cause is visible.
- A package verification failure fails the job even if the demo printed PASS, because
  verification runs again as a separate step.

## 9. What this environment does not provide

- A target toolchain, Zephyr SDK, hardware debugger or timing instrumentation.
- A signed release process or artifact attestation.
- A recipient environment for H1.

Those belong to the LAB increment and require architecture approval (DD-009).
