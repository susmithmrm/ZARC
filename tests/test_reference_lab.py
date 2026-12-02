"""Executable recording, replay, validation and offline-view regressions."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from lab_recording import SCENARIOS, load, save, validate, loads
from reference_lab import run
from recording_view import render

BINARY=Path(sys.argv.pop(1))

class ReferenceLab(unittest.TestCase):
    def test_scenarios_repeat(self):
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario):
                self.assertEqual(run(BINARY,scenario),run(BINARY,scenario))

    def test_save_and_view(self):
        record=run(BINARY,"invalid")
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/"record.json"
            save(record,p)
            self.assertEqual(record,load(p))
            with self.assertRaises(FileExistsError):
                save(record,p)
        page=render(record)
        self.assertIn("Offline logical-time experiment",page)
        self.assertIn("<td>45000</td>",page)
        self.assertNotIn("<script",page)

    def test_invalid_records(self):
        source=run(BINARY,"nominal")
        mutations=[
            lambda r:r.update(qualification_asserted=True),
            lambda r:r["frames"][0].update(input_quality=True),
            lambda r:r["frames"][1].update(generation=0),
            lambda r:r["frames"][1].update(now_ms=0),
            lambda r:r["frames"][0].update(temperature_mc=2**31),
            lambda r:r["frames"][0].update(extra=1),
            lambda r:r.update(frames=r["frames"]*25),
        ]
        for change in mutations:
            r=deepcopy(source)
            change(r)
            with self.assertRaises(ValueError):
                validate(r)
        with self.assertRaises(ValueError):
            loads('{"a":1,"a":2}')

if __name__=="__main__":
    unittest.main()
