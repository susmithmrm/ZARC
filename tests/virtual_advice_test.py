"""Synthetic arithmetic, invalidity and expiry only; no physical domain."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"/"lab"))
from virtual_advice import LinearFixture, PROFILE, MAX_TICK, evaluate_runtime_record


def model(weights=(2,-3)):
    return LinearFixture(weights,1,((-10,10),(-10,10)),5,4)


def run(m, values=(4,1), **kw):
    args=dict(profile=PROFILE,quality="SYNTHETIC_VALID",sample_tick=10,now=12)
    args.update(kw)
    return m.evaluate(values,**args)


class VirtualAdviceTests(unittest.TestCase):
    def test_exact_deterministic_inference(self):
        m=model()
        a=run(m)
        self.assertEqual(a.score,6)
        self.assertEqual(a.status,"ADVISORY_ABOVE_THRESHOLD")
        self.assertEqual(a,run(model()))
        self.assertEqual(a.authority,"NONE")
        self.assertIsNone(a.uncertainty)
        self.assertTrue(m.usable(a,13))
        self.assertFalse(m.usable(a,14))
        self.assertFalse(model((1,1)).usable(a,13))
        self.assertEqual(run(m,(0,0)).status,"ADVISORY_BELOW_THRESHOLD")

    def test_unavailable_expired_and_domain(self):
        m=model()
        for a,status in (
            (run(m,profile="other"),"UNAVAILABLE"),
            (run(m,quality="UNKNOWN"),"UNAVAILABLE"),
            (run(m,now=14),"EXPIRED"),
            (run(m,sample_tick=13),"UNAVAILABLE"),
            (run(m,(11,1)),"OUTSIDE_DOMAIN"),
            (run(m,(True,1)),"OUTSIDE_DOMAIN"),
            (run(m,(1,)),"OUTSIDE_DOMAIN"),
            (run(m,sample_tick=MAX_TICK,now=MAX_TICK),"UNAVAILABLE"),
        ):
            self.assertEqual(a.status,status)
            self.assertIsNone(a.score)
            self.assertFalse(m.usable(a,14))

    def test_runtime_record_advisory_only(self):
        row=dict(provenance="virtual_lab_only",timebase="logical_ms",tick=50,
                 boot=1,sequence=2,capability=1,value=2,quality=1,ready=True,
                 generation=2,sample_tick=50,source_sequence=2)
        advice=evaluate_runtime_record(row)
        self.assertEqual(advice.score,1)
        self.assertEqual(advice.authority,"NONE")
        self.assertEqual(evaluate_runtime_record({**row,"ready":False}).status,"UNAVAILABLE")
        self.assertEqual(evaluate_runtime_record({**row,"tick":150}).status,"EXPIRED")
        for changed in ({"capability":2},{"provenance":"physical"},{"sample_tick":51},
                        {"value":True},{"timebase":"wall"}):
            with self.assertRaises(ValueError):
                evaluate_runtime_record({**row,**changed})

    def test_bounded_model_construction(self):
        for weights in ((),(1,)*9,(True,2),(10001,1)):
            with self.assertRaises(ValueError):
                model(weights)
        with self.assertRaises(ValueError):
            LinearFixture((1,),0,((2,1),),0,1)
        with self.assertRaises(ValueError):
            run(model(),now=-1)


if __name__=="__main__":
    unittest.main()
