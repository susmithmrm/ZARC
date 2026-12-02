# Engineering contributions

Propose a change with a problem statement, affected requirement identifiers, alternatives, assumptions and a verification plan. Keep functional logic separate from operating-system and device ownership. Prefer bounded interfaces, explicit units and deterministic failure handling.

Every implementation change needs tests for nominal behavior, invalid inputs, boundary values and relevant failures. Document the configuration and environment used to collect evidence. A passing test is not a safety approval.

Reviewers must examine semantics, concurrency, resource bounds, dependency changes and failure propagation. Changes to requirements, interfaces or deployment policies need a corresponding impact analysis. Preserve third-party notices and do not submit proprietary supplier material without permission.

No release may claim a capability that lacks applicable evidence and an accountable acceptance decision. Report suspected security issues privately through the repository's available reporting channel; do not include sensitive vehicle data in public issues.
