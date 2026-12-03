# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Validate the identity handoff of two synthetic assembly stages.

The handoff is an evidence fixture, not an authorization or update service.
"""
from dataclasses import dataclass
import re


def _identifier(value):
    return type(value) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value) is not None


def _digest(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


@dataclass(frozen=True)
class Stage:
    stage_id: str
    controller: str
    component: str
    firmware_sha256: str
    configuration_sha256: str
    interface_profile: str
    update_owner: str


@dataclass(frozen=True)
class Handoff:
    record: str
    preceding: Stage
    following: Stage
    accountable_actor: str


@dataclass(frozen=True)
class Evidence:
    upstream: Stage
    downstream: Stage
    handoff: Handoff | None
    final_decision_owner: str
    findings: tuple[str, ...]

    @property
    def disposition(self):
        return "UNRESOLVED" if self.findings else "READY_FOR_FIXTURE_REVIEW"


def _validated_stage(stage):
    return type(stage) is Stage and all(
        _identifier(value)
        for value in (stage.stage_id, stage.controller, stage.component, stage.interface_profile, stage.update_owner)
    ) and _digest(stage.firmware_sha256) and _digest(stage.configuration_sha256)


def check(upstream, downstream, handoff, final_decision_owner):
    """Preserve both stage records even when the compatibility link is unresolved."""
    if not (_validated_stage(upstream) and _validated_stage(downstream) and _identifier(final_decision_owner)):
        raise ValueError("malformed fixture stage or decision owner")
    if handoff is not None and not (
        type(handoff) is Handoff
        and _identifier(handoff.record)
        and _identifier(handoff.accountable_actor)
        and _validated_stage(handoff.preceding)
        and _validated_stage(handoff.following)
    ):
        raise ValueError("malformed handoff record")

    findings = []
    if upstream.stage_id == downstream.stage_id or upstream.controller == downstream.controller:
        findings.append("SEPARATE_STAGE_CONTROL_NOT_SHOWN")
    if upstream.interface_profile != downstream.interface_profile:
        findings.append("INTERFACE_PROFILE_MISMATCH")
    if handoff is None:
        findings.append("HANDOFF_NOT_RECORDED")
    else:
        if handoff.preceding != upstream or handoff.following != downstream:
            findings.append("HANDOFF_SCOPE_MISMATCH")
        if handoff.accountable_actor != upstream.update_owner:
            findings.append("HANDOFF_DECLARED_OWNER_MISMATCH")
    return Evidence(upstream, downstream, handoff, final_decision_owner, tuple(findings))
