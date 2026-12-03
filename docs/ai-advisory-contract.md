<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Synthetic AI advisory provenance contract

ADOPT-058 and ADOPT-059 candidate scope: a host-only synthetic thermal sample and advisory can be classified with a bounded JSON fixture. Input requires source, units, quality, capture time, preprocessing version and fixture range; stale, incomplete and out-of-scope samples become unavailable and degraded samples are low confidence. Output requires an exact local or external fixture allocation, provider and model digest, schema, current provider epoch, validity timestamps, declared confidence and advisory-only semantics. The consumer suppresses values for expired, low-confidence, invalid and stale-epoch advice. Admitted advice is explicitly not confirmed physical state.

Run `python3 tests/test_ai_advisory_contract.py`. To classify your own synthetic fixture, use `python3 tools/ai_advisory_contract.py sample sample.json --now-ms 200` with `{"source":"synthetic-thermal","quality":"GOOD","unit":"milli-Celsius","sample_ms":100,"preprocessing":"temperature-v1","value":25000}`. See tests for the separate advice command's schema and the tool's help for current epoch arguments.

No inference, external processing or network call, physical control path, provider authentication, calibrated uncertainty, independently approved policy, target budget or acceptance. The caller supplies trustworthy time and current provider epochs; ordinary identifiers are not proof of authenticity. Validity boundaries are inclusive in this synthetic policy.
