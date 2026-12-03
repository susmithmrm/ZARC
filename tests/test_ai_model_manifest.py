# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from ai_model_manifest import validate

BLOB = dict(schema="zarc-fixture-affine/1", operator="AFFINE_I8", input_shape=[1],
            output_shape=[1], parameters=[-128, 127])
META = dict(schema="zarc-fixture-manifest/1", input=dict(name="input", shape=[1], dtype="int8"),
            output=dict(name="output", shape=[1], dtype="int8"), preprocessing="identity-int8/1",
            precision="int8", runtime="synthetic-int8-reader/1",
            provenance=dict(origin="SYNTHETIC", source_revision="a" * 40,
                            generator="zarc-affine-fixture/1"))


def encode(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def pair(blob=BLOB, metadata=META):
    data = encode(blob)
    return data, encode(dict(artifact_sha256=hashlib.sha256(data).hexdigest(), **metadata))


class ModelManifest(unittest.TestCase):
    def test_exact_identity(self):
        blob, metadata = pair()
        report = validate(blob, metadata)
        self.assertEqual(report["artifact_sha256"], hashlib.sha256(blob).hexdigest())
        self.assertEqual(report["manifest_sha256"], hashlib.sha256(metadata).hexdigest())
        self.assertFalse(report["authenticity_verified"])
        self.assertFalse(report["admitted"])

    def test_wrong_digest_and_length(self):
        blob, metadata = pair()
        for changed in (blob + b" ", b"x" * 4097, b""):
            with self.subTest(length=len(changed)), self.assertRaises(ValueError):
                validate(changed, metadata)
        with self.assertRaises(ValueError):
            validate(blob, b" " * 4097)

    def test_inspects_artifact_even_with_matching_digest(self):
        for changed in (dict(operator="UNSUPPORTED"), dict(input_shape=[2]),
                        dict(output_shape=[True]), dict(schema="zarc-fixture-affine/2"),
                        dict(parameters=[0, 128]), dict(parameters=[False, 1])):
            with self.subTest(change=changed), self.assertRaises(ValueError):
                validate(*pair(dict(BLOB, **changed)))

    def test_incompatible_manifest(self):
        for changed in (dict(runtime="synthetic-int8-reader/2"), dict(precision="float32"),
                        dict(schema="zarc-fixture-manifest/2"), dict(preprocessing="identity-int8/2"),
                        dict(provenance={}), dict(unrecognized=True)):
            with self.subTest(change=changed), self.assertRaises(ValueError):
                validate(*pair(metadata=dict(META, **changed)))
        meta = deepcopy(META)
        meta["output"]["shape"] = [2]
        with self.assertRaisesRegex(ValueError, "output schema"):
            validate(*pair(metadata=meta))

    def test_cli_emit_and_refuse(self):
        blob, meta = pair()
        with tempfile.TemporaryDirectory() as work:
            artifact, manifest = (Path(work) / name for name in ("fixture.json", "manifest.json"))
            artifact.write_bytes(blob)
            manifest.write_bytes(meta)
            command = [sys.executable, str(ROOT / "tools/ai_model_manifest.py"), str(artifact), str(manifest)]
            run = subprocess.run(command, capture_output=True, check=True, text=True)
            self.assertEqual(json.loads(run.stdout)["status"], "MATCHED_SYNTHETIC_ARTIFACT_ONLY")
            manifest.write_bytes(b'{"x":1,"x":2}')
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, "")
            self.assertIn("duplicate JSON field", run.stderr)


if __name__ == "__main__":
    unittest.main()
