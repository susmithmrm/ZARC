"""Optional same-provider MDF test. Not independent tool conformance."""
from pathlib import Path
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from reference_lab import run
from mdf_recording import export

BINARY=Path(sys.argv.pop(1))
class MDFTest(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/"reference.mf4"
            recording=run(BINARY,"invalid")
            export(recording,p)
            self.assertGreater(p.stat().st_size,0)
            with self.assertRaises(ValueError):
                export(recording,p)

if __name__=="__main__":
    unittest.main()
