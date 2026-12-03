# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from observation_retention import Retention,CLASSES,MAX_TIME
from reference_lab import run
BINARY=Path(sys.argv.pop(1))

def profile():
    return {k:{"capacity":2,"retention_ms":10,"sample_ms":0 if k=="fault" else 2} for k in CLASSES}
def record(f):
    return {"generation":f["generation"],"temperature_mc":f["temperature_mc"],"fault":f["fault"],
            "quality":f["input_quality"],"simulated_demand_permille":f["simulated_demand_permille"]}

class RetentionTest(unittest.TestCase):
    def test_actual_records_and_overload(self):
        rows=run(BINARY,"invalid")["frames"]
        store=Retention(profile())
        a=record(rows[0]);f=record(rows[3])
        self.assertEqual(store.offer("telemetry",0,a),"RETAINED")
        self.assertEqual(store.offer("telemetry",1,a),"SAMPLED_OUT")
        self.assertEqual(store.offer("telemetry",2,a),"RETAINED")
        for _ in range(1000):self.assertEqual(store.offer("telemetry",4,a),"OVERLOAD_DROPPED")
        self.assertEqual(store.offer("fault",4,f),"RETAINED")
        self.assertEqual(store.offer("fault",4,f),"RETAINED")
        self.assertEqual(store.offer("fault",4,f),"OVERLOAD_DROPPED")
        s=store.snapshot(10)
        self.assertEqual(s["classes"]["telemetry"]["counts"],{"offered":1003,"admitted":2,"sampled_out":1,"overload_dropped":1000,"expired":0,"retained":2})
        self.assertEqual(s["classes"]["fault"]["counts"]["retained"],2)
        self.assertEqual(s["classes"]["log"]["counts"]["retained"],0)
        self.assertEqual(s["classes"]["trace"]["counts"]["retained"],0)
        self.assertEqual(store.snapshot(11)["classes"]["telemetry"]["counts"]["expired"],1)
        self.assertEqual(store.offer("telemetry",11,a),"RETAINED")
        self.assertEqual(store.snapshot(22)["retained_record_count"],0)
        with self.assertRaises(ValueError):store.snapshot(21)
    def test_validation_and_detached_snapshot(self):
        p=profile();store=Retention(p);p["fault"]["capacity"]=999
        rows=run(BINARY,"nominal")["frames"];a=record(rows[0])
        store.offer("fault",0,a);a["fault"]=8
        snapshot=store.snapshot(0);snapshot["classes"]["fault"]["records"][0]["record"]["fault"]=9
        self.assertEqual(store.snapshot(0)["classes"]["fault"]["records"][0]["record"]["fault"],0)
        before=store.snapshot(0)
        for bad in (dict(a,quality=True),dict(a,generation=MAX_TIME+1),dict(a,unexpected=0)):
            with self.assertRaises(ValueError):store.offer("fault",1,bad)
        self.assertEqual(before,store.snapshot(0))
        with self.assertRaises(ValueError):Retention({k:{"capacity":256,"retention_ms":1,"sample_ms":0} for k in CLASSES})

if __name__=="__main__":unittest.main()
