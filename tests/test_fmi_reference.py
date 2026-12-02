# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import math
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from fmi_reference import compare,review_archive,DT,STEPS
from lab_recording import digest
class Reference(unittest.TestCase):
    def test_grid(self):
        good=[(i*DT,(1-DT)**i) for i in range(STEPS+1)]
        self.assertEqual(len(compare(good)),STEPS+1)
        with self.assertRaises(ValueError):compare([(i*DT,math.exp(-i*DT)) for i in range(STEPS+1)])
        for bad in (good[:-1],good[:2]+[(1,0)]+good[3:],good[:10]+[(.1,100)]+good[11:]):
            with self.assertRaises(ValueError):compare(bad)
    def test_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"reference.fmu"
            with zipfile.ZipFile(p,"w") as a:a.writestr("modelDescription.xml","fixture")
            review_archive(p,digest(p))
            with self.assertRaises(ValueError):review_archive(p,"0"*64)
            with zipfile.ZipFile(p,"a") as a:a.writestr("../outside","bad")
            with self.assertRaises(ValueError):review_archive(p,digest(p))
if __name__=="__main__":unittest.main()
