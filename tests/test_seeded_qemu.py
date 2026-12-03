# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from seeded_qemu import select,SUITE
class Qemu(unittest.TestCase):
    def test_select(self):
        suite={"name":SUITE,"platform":"qemu_cortex_m3","status":"passed","testcases":[{"status":"passed"}]}
        self.assertEqual(select({"testsuites":[suite]}),suite)
        for bad in (dict(suite,status="notrun"),dict(suite,platform="native_sim"),dict(suite,testcases=[]),dict(suite,testcases=[{"status":"failed"}])):
            with self.assertRaises(ValueError):select({"testsuites":[bad]})
        with self.assertRaises(ValueError):select({"testsuites":[suite,suite]})
if __name__=="__main__":unittest.main()
