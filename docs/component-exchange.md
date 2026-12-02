<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Scoped component exchange

The local exchange reference separates metadata disclosure, fixture compatibility and accountable endorsement.

| Stage | What the reference checks |
|---|---|
| Metadata view | The caller-declared recipient, owner, component, version and metadata-only grant match. Private payload is not returned. |
| Fixture comparison | The versioned composition-v2 fixture has a matching digest and contains the requested component. The existing composition validator determines structural compatibility. |
| Ecosystem record | The declared fixture disposition agrees with the report; withdrawn and unreviewed records remain distinct. Qualification and endorsement remain false. |

## Reproduce

```sh
python tests/test_component_exchange.py
```

The published [composition fixture](../lab/exchange/composition-v2.json) supplies reproducible compatible and incompatible inputs. The [implementation](../tools/component_exchange.py) is a local reference; see [composition](composition.md) and [scoped evidence](scoped-evidence.md) for related contracts.

## Scope and evidence

Candidate paths: ENG-018, ENG-019 and ENG-020. Caller identity, grant authority and independent integrator execution are not authenticated or verified. The fixture verdict is not general interoperability, production access control or third-party certification. Independent review remains open.
