# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import struct
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from native_build_facts import inspect,combine,BOARDS

def fixture(root,board):
    root.mkdir()
    content={
        "board.txt":board+"\n","zarc-commit.txt":"a"*40+"\n","zephyr-commit.txt":"b"*40+"\n",
        ".config":f'CONFIG_BOARD="{board}"\nCONFIG_ZTEST=y\nCONFIG_PRINTK=y\n',
        "zephyr.dts":f'/dts-v1/; / {{ model = "{board}"; compatible = "test,{board}"; chosen {{}}; }};',
        "common-source-blobs.txt":"same fixture","zephyr-frozen.yml":"same fixture","CMakeCache.txt":"fixture","zephyr.map":"fixture"}
    for k,v in content.items():(root/k).write_text(v)
    header=bytearray(52);header[:7]=b"\x7fELF\x01\x01\x01";struct.pack_into("<H",header,18,40)
    (root/"zephyr.elf").write_bytes(header+board.encode())

class Facts(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/b for b in BOARDS]
            for p,b in zip(paths,BOARDS):fixture(p,b)
            r=combine(paths);self.assertEqual(len(r["boards"]),2)
            self.assertEqual(r["physical_execution"],"NOT RUN")
            self.assertFalse(r["qualification_asserted"])
            (paths[1]/"common-source-blobs.txt").write_text("different")
            with self.assertRaises(ValueError):combine(paths)
            (paths[0]/".config").write_text('CONFIG_BOARD="other"\nCONFIG_ZTEST=y\nCONFIG_PRINTK=y\n')
            with self.assertRaises(ValueError):inspect(paths[0])
if __name__=="__main__":unittest.main()
