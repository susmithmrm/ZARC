"""Publish the signed requirements and engineering portal as static HTML."""

import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs/requirements/5.0.0"
TAG = "requirements-v5.0.0"

sys.path.insert(0, str(ROOT / "tools"))

from zarc_site.build import build as build_site  # noqa: E402


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify_baseline() -> None:
    subprocess.run(
        [sys.executable, str(ROOT / "docs/verify_requirements_5.py"), "--require-approved"],
        check=True,
    )
    tag = _git("rev-parse", f"{TAG}^{{commit}}")
    subprocess.run(
        ["git", "diff", "--quiet", tag, "--", str(BASELINE.relative_to(ROOT))],
        cwd=ROOT,
        check=True,
    )


def build(output: Path) -> None:
    verify_baseline()
    result = build_site(output)
    site = result["site"]
    counts = site.counts
    print(
        f"Built {result['pages']} pages from {counts['requirements']} approved requirements "
        f"and {counts['clauses']} scoped clauses at {site.checkout[:12]}."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    try:
        build(parser.parse_args().output.resolve())
    except (OSError, ValueError, SystemExit, subprocess.CalledProcessError) as error:
        parser.exit(1, f"requirements portal: {error}\n")
