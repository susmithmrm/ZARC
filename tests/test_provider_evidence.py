# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Synthetic report-ingestion tests with actual C host observations; not provider execution evidence."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from provider_evidence import collect,hosts
from reference_lab import run
from lab_recording import SCENARIOS,save
BINARY=Path(sys.argv.pop(1))

class Inventory(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for s in SCENARIOS:save(run(BINARY,s),root/(s+"-host.json"))
            ref=hosts(root);self.assertFalse(collect(ref,{})["all_present"])
            f={"schema":1,"provider":"upstream-qemu-zephyr","board":"qemu_cortex_m3",
               "source_commit":ref["nominal"]["source_commit"],"comparison":"exact logical frame match",
               "elf_sha256":"a"*64,"zephyr_commit":"b"*40,"manifest_sha256":"c"*64,
               "raw_log_sha256":"d"*64,"twister_report_sha256":"e"*64,
               "qualification_asserted":False,"scenarios":{s:r["frames"] for s,r in ref.items()}}
            target=root/"comparison.json";target.write_text(json.dumps(f))
            result=collect(ref,{"qemu":root})
            self.assertEqual(result["providers"]["qemu"]["status"],"MATCHED_LOGICAL_FRAMES")
            self.assertFalse(result["qualification_asserted"]);self.assertFalse(result["all_present"])
            for changes in ({"source_commit":"0"*40},{"qualification_asserted":True},{"elf_sha256":"bad"},
                            {"scenarios":{}},{"board":"other"}):
                target.write_text(json.dumps({**f,**changes}))
                with self.assertRaises(ValueError):collect(ref,{"qemu":root})
            with self.assertRaises(ValueError):collect(ref,{"fake":root})
if __name__=="__main__":unittest.main()
