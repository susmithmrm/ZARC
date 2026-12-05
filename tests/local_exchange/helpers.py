"""Shared test helpers."""

from __future__ import annotations

import shutil
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "local-engineering"
WORKSPACE = FIXTURES / "supplier-workspace"
CASES = FIXTURES / "cases"
EXPECTED = FIXTURES / "expected" / "inventory.json"


def force_rmtree(path: Path) -> None:
    path = Path(path)
    if not path.exists():
        return
    for item in path.rglob("*"):
        try:
            item.chmod(stat.S_IWRITE)
        except OSError:
            pass
    shutil.rmtree(path, ignore_errors=True)
