"""Test native replay ingestion; synthetic input is not simulator evidence."""
from pathlib import Path
import json
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from native_replay import parse_output
from lab_recording import SCENARIOS
from reference_lab import run

BINARY=Path(sys.argv.pop(1))

class NativeReplayTest(unittest.TestCase):
    def fixture(self):
        return "\n".join(
            "ZARC_FRAME "+scenario+" "+json.dumps(frame)
            for scenario in SCENARIOS for frame in run(BINARY,scenario)["frames"]
        )+"\nZARC_REPLAY_COMPLETE\n"

    def test_ingestion(self):
        self.assertEqual(len(parse_output(self.fixture())),4)

    def test_missing_completion(self):
        with self.assertRaises(ValueError):
            parse_output(self.fixture().replace("ZARC_REPLAY_COMPLETE",""))

    def test_missing_frame(self):
        with self.assertRaises(ValueError):
            parse_output("\n".join(self.fixture().splitlines()[1:]))

    def test_duplicate_completion(self):
        with self.assertRaises(ValueError):
            parse_output(self.fixture()+"ZARC_REPLAY_COMPLETE\n")

if __name__=="__main__":
    unittest.main()
