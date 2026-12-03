# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Exercise component-scoped advisory triage with synthetic identities only."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Advisory:
    intake: str
    component: str
    affected_versions: frozenset[str]
    owner: str
    notification_decision: str
    remediation_decision: str
    verification: str | None


def evaluate(advisory, release, inventory):
    """Return one immutable drill result; do not notify or change release state."""
    if (
        not isinstance(advisory, Advisory)
        or not advisory.intake
        or not advisory.component
        or not advisory.affected_versions
        or not advisory.owner
        or not release
        or advisory.notification_decision not in {"PENDING", "NOTIFY", "NOT_REQUIRED"}
        or advisory.remediation_decision not in {"PENDING", "FIX", "MITIGATE"}
    ):
        raise ValueError("invalid drill inputs")
    exact = inventory.get(advisory.component)
    if not exact:
        disposition = "INVENTORY_UNRESOLVED"
    elif exact not in advisory.affected_versions:
        disposition = "VERSION_NOT_AFFECTED_IN_FIXTURE"
    elif advisory.notification_decision == "PENDING" or advisory.remediation_decision == "PENDING":
        disposition = "DECISION_UNRESOLVED"
    elif not advisory.verification:
        disposition = "VERIFICATION_UNRESOLVED"
    else:
        disposition = "DECISIONS_RECORDED_IN_FIXTURE"
    return (
        release, advisory.intake, advisory.component, exact, advisory.owner,
        advisory.notification_decision, advisory.remediation_decision, advisory.verification,
        disposition, disposition.endswith("_UNRESOLVED"),
    )
