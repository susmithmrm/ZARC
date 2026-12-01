# Verification trace and hardware evidence

The [authoritative Z12 register](architecture/12-Requirements-Verification.csv) defines the requirement IDs, design references, verification methods and acceptance conditions. The [requirement trace](REQUIREMENT-TRACE.csv) defines open evidence allocations; candidate implementation and test paths are assigned as engineering review progresses. A candidate path does not claim that a requirement is verified or accepted.

## Structural trace check

Run the structural check from the repository root:

```sh
python tools/verify_evidence.py --trace-only
```

## Release evidence gate

A release gate additionally requires an externally reviewed evidence JSON, a selected configuration and exact commit. It checks one entry per requirement, approved applicability, verdict, verification method, review fields and hash of a raw evidence artifact. It cannot independently authenticate reviewers or judge the adequacy of evidence; that remains an engineering responsibility. The structural tool treats ALL as mandatory; the implementation phase must integrate Z09's explicit configuration, release and portfolio scope and the VER-023 applicability resolver. A portfolio obligation cannot be waived by an individual image selection. A release with missing evidence fails.

```sh
python tools/verify_evidence.py --evidence /path/to/evidence.json --configuration approved-bench --commit FULL_COMMIT_SHA
```

## Benign hardware-in-the-loop procedure

Select a lab board, approved independent indicator feedback instrumentation, pinned firmware/build/configuration, and measured clock/uncertainty. Obtain board-owner approval and isolate from real vehicle actuators. Perform nominal admission, link disconnection and independent measured feedback, then repeat for timeout, stale data, resets and saturation. Record electrical and timing evidence separately; no universal safe reaction is prescribed.

The observation evaluator accepts a JSON plan containing board, firmware_sha256, configuration, instrument, clock, procedure, max_feedback_ms and expected_value. The trace is a JSON array of monotonic time_ms/event records: admitted, link_disconnected and feedback with value, quality VALID and source independent_instrument. The evaluator checks a single disconnected-feedback scenario and hashes raw data. It does not operate hardware, prove instrument independence or replace other required HIL tests.

```sh
python tools/hil_observations.py --plan /path/to/approved-plan.json --trace /path/to/raw-trace.json
```

Actual target selection, electrical evidence, complete scenario suite, HIL traces, watchdog reset, flash interruption, resource and timing measurements and responsible approval are required.

## Coverage and evidence allocation

Apply [Z09](architecture/09-Verification-Engineering.md) and the [verification record template](architecture/templates/Verification-Record-Template.md). The implementation phase must validate the evidence tooling against the full Z12 selection and reviewer rules; a structural trace check does not demonstrate that the tool implements every required acceptance rule. Separate software, simulated, physical and independent qualification records. For portfolio acceptance, plan conventional CAN, CAN FD and LIN peer tests, a hybrid/zonal reference of at least four physical controllers, two MCU vendors and the allocated target classes. No hardware work is authorized by this document alone.
