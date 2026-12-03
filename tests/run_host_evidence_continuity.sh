#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
set -euo pipefail

root=$(git rev-parse --show-toplevel)
work=$(mktemp -d)
output=$(realpath -m "$1")
mkdir -p "$output"
cleanup() {
  for tree in "$work"/checkout-*; do
    if [ -e "$tree/.git" ]; then git -C "$root" worktree remove --force "$tree"; fi
  done
  rm -rf "$work"
}
trap cleanup EXIT
export PYTHONDONTWRITEBYTECODE=1

check_case() {
  label=$1
  revision=$2
  expected=$3
  old=$(git -C "$root" rev-parse "$revision^1")
  new=$(git -C "$root" rev-parse "$revision")
  before="$output/$label/before"
  after="$output/$label/after"
  old_tree="$work/checkout-$label-before"
  new_tree="$work/checkout-$label-after"
  git -C "$root" worktree add --quiet --detach "$old_tree" "$old"
  git -C "$root" worktree add --quiet --detach "$new_tree" "$new"
  tool="$root/tools/host_evidence_continuity.py"
  before_sha=$(python "$tool" capture "$old_tree" "$before")
  after_sha=$(python "$tool" capture "$new_tree" "$after")
  printf '%s\n' "$before_sha" > "$before/manifest.sha256"
  printf '%s\n' "$after_sha" > "$after/manifest.sha256"
  python "$tool" compare "$root" "$before" "$before_sha" "$after" "$after_sha" > "$output/$label/comparison.json"
  python - "$output/$label/comparison.json" "$expected" <<'PY'
import json
import sys
with open(sys.argv[1]) as f:
    report = json.load(f)
assert report["disposition"] == sys.argv[2], report
assert report["logical_outputs_equal"], report
assert report["independent_review"] == "OPEN", report
assert report["accepted_evidence_reuse"] is False, report
assert report["required_tests_waived"] is False, report
print(report["disposition"])
PY
  rm -- "$before/thermal-host" "$after/thermal-host"
}
check_case recorder-change 0be9b306f010f7bfd490b80c4ef442573c215110 INVALIDATED
check_case docs-only 51e58914a0bc8fb526bf9ec5468f99064b53d5ae PRESERVED_FOR_REVIEW
check_case unclassified-tool f20127e72ffa201af6c6910a1f2de441eda73074 UNKNOWN_IMPACT
git -C "$root" rev-parse HEAD > "$output/analysis-checkout.txt"
