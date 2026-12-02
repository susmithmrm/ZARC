# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from reference_plant import *

class Plant(unittest.TestCase):
    def test_equilibrium_and_energy(self):
        result=run(1000,500)
        self.assertEqual(result,run(1000,500))
        expected=5*(1-math.exp(-1))
        self.assertAlmostEqual(result["frames"][-1]["speed_m_s"],expected,places=10)
        self.assertTrue(all(abs(f["energy_residual_j"])<1e-4 for f in result["frames"]))
        self.assertGreater(result["frames"][-1]["temperature_k"],AMBIENT)
        self.assertLess(result["frames"][-1]["battery_j"],CAPACITY)
    def test_rest_and_drag(self):
        f=run(10,0)["frames"][-1]
        self.assertEqual(f["speed_m_s"],0)
        self.assertEqual(f["battery_j"],CAPACITY)
        g=run(100,0,initial_speed=10)["frames"][-1]
        self.assertAlmostEqual(g["speed_m_s"],10*math.exp(-.1),places=10)
        self.assertGreater(g["temperature_k"],AMBIENT)
    def test_invalid(self):
        for args in ((0,1),(10001,1),(10,-1),(10,float("nan")),(10,1001)):
            with self.assertRaises(ValueError): run(*args)
        with self.assertRaises(ValueError): run(10,500,initial_temp=200)
if __name__=="__main__": unittest.main()
