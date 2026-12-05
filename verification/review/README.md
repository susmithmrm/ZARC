# Independent architecture review preparation

Development merge does not approve the architecture. Issue #318 is the authority
checklist. Run the existing frozen-baseline and architecture verifiers and then:

```sh
python tools/generate_independent_review_pack.py --out build/independent-review
```

The generated JSON and CSV contain every one of the 380 requirements and 46
clauses with the frozen source text, acceptance criterion and current draft
allocation. JSON also includes all 27 deliverables, ADRs, views, risks, change
requests, prior internal findings, exact commit and file digests. All review
fields are blank or NOT REVIEWED; this is a reproducible work list, not a
reviewer's conclusions. The reviewer must record competence, independence,
conflicts, findings, rationale, evidence and an authentic decision. No code
automatically marks the architecture approved.

## Physical correlation preparation

The [candidate correlation plan](physical-correlation.md) is a review input,
not authorization for LAB procurement or execution. Issue #319 remains open
for the independently authorized recipient H1 exercise.
