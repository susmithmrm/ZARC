# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from native_memory_evidence import linker_regions,load_segments,summarize

MAP="""Memory Configuration

Name             Origin             Length             Attributes
FLASH            0x08000000         0x00080000         xr
RAM              0x20000000         0x00020000         xrw
IDT_LIST         0xfffff000         0x00001000         rw
*default*        0x00000000         0xffffffff

Linker script and memory map
"""
ELF="""Program Headers:
  Type Offset VirtAddr PhysAddr FileSiz MemSiz Flg Align
  LOAD 0x001000 0x08000000 0x08000000 0x01000 0x01000 R E 0x1000
  LOAD 0x002000 0x20000000 0x08001000 0x00100 0x01000 RW 0x1000
  LOAD 0x003000 0x20001000 0x20001000 0x00000 0x00200 RW 0x1000
"""
class Memory(unittest.TestCase):
    def test_regions_and_loads(self):
        r=summarize(linker_regions(MAP),load_segments(ELF))
        self.assertEqual(r["regions"]["FLASH"]["union_bytes"],0x1100)
        self.assertEqual(r["regions"]["RAM"]["union_bytes"],0x1200)
        self.assertEqual(r["regions"]["RAM"]["extent_remaining_bytes"],0x20000-0x1200)
        self.assertTrue(r["complete_load_range_classification"])
        self.assertEqual(r["RT-012"],"OPEN")
        self.assertEqual(r["runtime_high_water"],"NOT RUN")
        self.assertFalse(r["qualification_asserted"])
    def test_holes_and_unallocated(self):
        s=load_segments(ELF)
        s.append(dict(s[2],virtual=0x20002000,physical=0x20002000))
        s.append(dict(s[2],virtual=0x40000000,physical=0x40000000))
        r=summarize(linker_regions(MAP),s)
        self.assertEqual(r["regions"]["RAM"]["union_bytes"],0x1400)
        self.assertEqual(r["regions"]["RAM"]["extent_from_region_origin_bytes"],0x2200)
        self.assertFalse(r["complete_load_range_classification"])
        self.assertEqual(r["unresolved_ranges"],[{"segment":4,"range":"VIRTUAL_MEMORY"}])
        self.assertEqual(r["RT-012"],"OPEN")
    def test_invalid(self):
        for raw in (MAP.replace("FLASH","OTHER"),MAP.replace("0x20000000","0x08000000"),MAP+MAP):
            with self.assertRaises(ValueError):linker_regions(raw)
        for raw in ("",ELF.replace("0x00100 0x01000","0x02000 0x01000"),
                    ELF.replace("0x20001000","0xffffffff")):
            with self.assertRaises(ValueError):load_segments(raw)
if __name__=="__main__":unittest.main()
