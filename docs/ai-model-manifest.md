<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Synthetic model artifact manifest

ADOPT-056 candidate scope: `python3 tools/ai_model_manifest.py FIXTURE MANIFEST` checks a fixed toy affine int8 fixture without executing it. The manifest declares exact artifact SHA-256, typed scalar input/output, versioned preprocessing, precision, runtime and provenance. The reader also parses the hashed fixture independently to reject unsupported schema, operation, shape or parameters. Output includes a separate digest of the manifest so evidence can bind both input byte streams, and never reports production model admission or authenticity.

Run `python3 tests/test_ai_model_manifest.py` for the valid fixture, negative cases and CLI checks. This is not a general model format, deployment verifier, signature check, inference benchmark, or replacement for approved model provenance, runtime validation and acceptance.
