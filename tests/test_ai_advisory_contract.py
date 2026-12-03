# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import contextlib
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from ai_advisory_contract import assess_advice, assess_sample, load_record, main

SAMPLE = dict(source="synthetic-thermal", quality="GOOD", unit="milli-Celsius",
              sample_ms=100, preprocessing="temperature-v1", value=25000)
EPOCHS = dict(local="1" * 32, external="2" * 32)
ADVICE = dict(allocation="local", provider="fixture-local", model_digest="a" * 64,
              epoch=EPOCHS["local"], schema="thermal-advice-v1", generated_ms=100,
              valid_until_ms=200, confidence_permille=700, semantics="ADVISORY_ONLY",
              advice="REVIEW_SAMPLE")


class AdvisoryContract(unittest.TestCase):
    def assert_rejected(self, output, status="UNAVAILABLE"):
        self.assertEqual(output["status"], status)
        self.assertIsNone(output["value"])
        self.assertTrue(output["advisory_only"])

    def test_input_validity_boundaries(self):
        for value in (-40000, 125000):
            self.assertEqual(assess_sample(dict(SAMPLE, value=value), 200)["value"], value)
        for change in (
            dict(source="unknown"), dict(unit="C"), dict(preprocessing="temperature-v2"),
            dict(sample_ms=201), dict(value=-40001), dict(value=125001), dict(value=True),
            dict(quality="MISSING"), dict(unapproved_metadata=1),
        ):
            with self.subTest(change=change):
                self.assert_rejected(assess_sample(dict(SAMPLE, **change), 200))
        self.assert_rejected(assess_sample({k: v for k, v in SAMPLE.items() if k != "source"}, 200))
        self.assert_rejected(assess_sample(SAMPLE, 201))
        self.assert_rejected(assess_sample(dict(SAMPLE, quality="DEGRADED"), 200), "LOW_CONFIDENCE")

    def test_advice_validity_and_restart(self):
        self.assertEqual(assess_advice(ADVICE, 200, EPOCHS)["status"], "USABLE_ADVICE")
        self.assert_rejected(assess_advice(ADVICE, 201, EPOCHS))
        self.assert_rejected(assess_advice(ADVICE, 199, dict(EPOCHS, local="3" * 32)))
        self.assert_rejected(assess_advice(dict(ADVICE, confidence_permille=699), 200, EPOCHS),
                             "LOW_CONFIDENCE")
        for change in (
            dict(provider="unknown"), dict(model_digest="0" * 64), dict(schema="v2"),
            dict(generated_ms=201), dict(valid_until_ms=351), dict(confidence_permille=True),
            dict(confidence_permille=1001), dict(semantics="CONFIRMED_STATE"),
            dict(advice="CHANGE_ACTUATOR"), dict(extra="ignored?"),
        ):
            with self.subTest(change=change):
                self.assert_rejected(assess_advice(dict(ADVICE, **change), 200, EPOCHS))
        self.assert_rejected(assess_advice({k: v for k, v in ADVICE.items() if k != "provider"},
                                          200, EPOCHS))
        self.assert_rejected(assess_advice(dict(ADVICE, allocation=[]), 200, EPOCHS))

    def test_provider_allocations_do_not_cross(self):
        self.assert_rejected(assess_advice(dict(ADVICE, allocation="external"), 200, EPOCHS))
        external = dict(ADVICE, allocation="external", provider="fixture-external",
                        model_digest="b" * 64, epoch=EPOCHS["external"])
        self.assertEqual(assess_advice(external, 200, EPOCHS)["value"], "REVIEW_SAMPLE")
        with self.assertRaises(ValueError):
            assess_advice(ADVICE, 200, dict(local=EPOCHS["local"]))

    def test_size_and_duplicate_controls(self):
        for raw in (b" " * 4097, b'{"a": 1, "a": 2}', b'\xff', b'{"unused": NaN}'):
            with self.subTest(raw=raw[:12]), patch.object(Path, "open", return_value=io.BytesIO(raw)):
                with self.assertRaises(ValueError):
                    load_record(Path("fixture.json"))

    def test_cli_emit_and_refusal(self):
        with patch.object(Path, "open", return_value=io.BytesIO(json.dumps(SAMPLE).encode())), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["sample", "fixture.json", "--now-ms", "200"]), 0)
            self.assertEqual(json.loads(out.getvalue())["value"], 25000)
        with patch.object(Path, "open", return_value=io.BytesIO(json.dumps(ADVICE).encode())), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["advice", "fixture.json", "--now-ms", "200",
                                   "--local-epoch", EPOCHS["local"],
                                   "--external-epoch", EPOCHS["external"]]), 0)
            self.assertEqual(json.loads(out.getvalue())["status"], "USABLE_ADVICE")
        with patch.object(Path, "open", return_value=io.BytesIO(b'{"x":1,"x":2}')), \
                contextlib.redirect_stderr(io.StringIO()) as out:
            self.assertEqual(main(["sample", "fixture.json", "--now-ms", "200"]), 2)
            self.assertIn("duplicate JSON field", out.getvalue())


if __name__ == "__main__":
    unittest.main()
