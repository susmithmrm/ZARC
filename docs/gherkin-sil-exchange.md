<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Portable Gherkin host SIL test-bench candidate

ENG-014 preparation. Transfer one unmodified
[Cucumber Gherkin](https://cucumber.io/docs/gherkin/reference/) scenario outline
and four replay vectors between [Behave](https://behave.readthedocs.io/)
in Python and [Cucumber.js](https://github.com/cucumber/cucumber-js) in Node.
The fixtures specify the same logical actions and expectations in plain text;
tool-specific bindings own only start, capture and assertion. Both independent
test systems execute the same CMake-built `zarc_record` software-in-the-loop
binary. Their separately parsed verdict vectors and raw output digests must
match. Both must fail when the same expected fault is deliberately wrong.

```sh
mkdir -p build
bash tests/gherkin-sil/run.sh build/gherkin-sil
```

The check requires CMake and a C compiler, Python with venv, Node and npm, and
access to public PyPI and npm packages. The two test tool installs are isolated
and lockfile pinned; npm install scripts are disabled. They are test-only, not
runtime requirements. CI records exact source and fixture hashes, package
versions, application output, independent logs, negative outcomes and binding
source-line counts as a mapping-effort proxy (not labor or productivity).

Gherkin was chosen as an open exchange syntax for this narrow logical SIL
case. It is not a full standardized bench API with model/port/time control and
is not an ASAM XIL implementation or equivalent conformance claim. MIL and
HIL are not run. Equivalent external-interface selection, independently
admitted tooling and reviewer disposition remain open.
