<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Synthetic affine conversion evaluation

ADOPT-065 partial candidate. Run `python3 tools/ai_quantization_eval.py` to compare exact rational reference scores against a real int8 conversion and bounded integer accumulation over 49 predefined input pairs. Report both per-case numeric error and a benign threshold label. Points within the declared uncertainty margin are reported, not counted as demonstrated task agreement. Candidate limits are documented in the tool; an int8 perturbation must fail and unrepresentable inputs are refused rather than silently saturated. The report retains exact model and dataset hashes.

No learned model, real dataset, independent provider, acceleration path, real workload performance, approved tolerance or acceptance. Run `python3 tests/test_ai_quantization_eval.py` for arithmetic and refusal regressions.
