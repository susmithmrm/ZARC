# ZARC Security Policy

## Scope and supported versions

Please report security concerns affecting the current default branch and published ZARC releases. Include the affected version or commit. Support for older versions is assessed case by case.

## Reporting a vulnerability

Submit a confidential report using [GitHub private vulnerability reporting](https://github.com/zarc-labs/ZARC/security/advisories/new). Do not disclose sensitive details or credentials in public issues, discussions, or pull requests.

The accountable repository maintainer is Drisya Chandrika Surendran ([@NewtonRedRing](https://github.com/NewtonRedRing)). The maintainer must confirm that private vulnerability reporting is enabled and reachable in the repository settings before relying on it as the active intake channel. This policy does not promise a response time or establish an external service level.

Please include the affected component, version, potential impact, and relevant sanitized diagnostic information. Never include live secrets or personal data.

## Triage and coordinated response

The maintainer records intake privately, identifies affected releases and components, assesses impact and severity, assigns remediation ownership, and decides whether mitigation or coordinated disclosure is needed. A fix is verified against the affected scope before release. Public disclosure is coordinated after affected parties have had a reasonable opportunity to respond; the decision and unresolved risks are retained with the response record.

Do not test systems without authorization. Safe research must not access third-party data or disrupt services.

## Synthetic response drill

The repository includes a fictional, test-only response record at `tests/fixtures/security/synthetic-advisory.json`. Validate its stage ordering and no-notification guard with:

```sh
python tools/security_response_drill.py
```

The check has no network or repository-setting side effects. It validates a synthetic record only; it is not a real incident response, human triage exercise, contact-channel verification, or security assessment.
