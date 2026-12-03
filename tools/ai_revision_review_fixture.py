# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Offline synthetic revision exercise, not deployment authority."""
import json
from ai_quantization_eval import convert, digest, evaluate


def evidence(model):
    r = evaluate(model)
    return dict(model=r["model_sha256"], report=digest(r), passed=r["fixture_passed"])


def fixture_review(base, candidate):
    return dict(policy="fixture-v1", reviewer="fixture-reviewer", impact="synthetic-affine-change",
                old=base["model"], proposed=candidate["model"], report=candidate["report"])


def check(before, proposed, submitted=None, review=None):
    base, candidate = evidence(before), evidence(proposed)
    if base["model"] == candidate["model"]:
        return "NO_CHANGE"
    if submitted != candidate or not candidate["passed"]:
        return "BLOCKED_EVALUATION"
    if review != fixture_review(base, candidate):
        return "BLOCKED_REVIEW"
    return "ELIGIBLE_OFFLINE_FIXTURE_ONLY"


def replay():
    before = convert()
    proposed = (before[0], before[1] + 1)
    candidate = evidence(proposed)
    review = fixture_review(evidence(before), candidate)
    failed = ((127, -128), before[1])
    decisions = dict(missing_evaluation=check(before, proposed, None, review),
                     missing_review=check(before, proposed, candidate),
                     exact_fixture=check(before, proposed, candidate, review),
                     changed_after_review=check(before, (before[0], before[1]+2), candidate, review),
                     failed_evaluation=check(before, failed, evidence(failed), review))
    if decisions != dict(missing_evaluation="BLOCKED_EVALUATION", missing_review="BLOCKED_REVIEW",
                         exact_fixture="ELIGIBLE_OFFLINE_FIXTURE_ONLY",
                         changed_after_review="BLOCKED_EVALUATION", failed_evaluation="BLOCKED_EVALUATION"):
        raise ValueError("unexpected fixture disposition")
    return dict(candidate=candidate, fixture_review=review, production_authorized=False,
                decisions=decisions)


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
