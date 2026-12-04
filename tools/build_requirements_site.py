"""Publish the approved requirements catalog as static HTML."""

import argparse
import csv
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "docs/requirements/5.0.0"
REPO = "https://github.com/zarc-labs/ZARC"
TAG = "requirements-v5.0.0"
SCOPES = {
    "H0": "Local preflight",
    "H1": "Independent handoff",
    "D": "Stable specification",
    "LAB": "Embedded reference",
    "P": "Deployment profile",
    "PORT": "Portfolio outcome",
    "R": "Formal recognition",
}


def rows(filename):
    with (BASELINE / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def requirement_card(row, clauses, verification):
    identifier = escape(row["ID"])
    scope = escape(row["Scope"])
    refinements = "".join(
        f'<section class="clause" id="{escape(clause["Clause_ID"])}">'
        f'<h3>{escape(clause["Clause_ID"])} <span>{escape(clause["Scope"])}</span></h3>'
        f'<p>{escape(clause["Requirement"])}</p>'
        f'<p><strong>Acceptance</strong> {escape(clause["Acceptance"])}</p></section>'
        for clause in clauses
    )
    return (
        f'<article class="requirement" id="{identifier}" data-scope="{scope}">'
        f'<h2><a href="#{identifier}">{identifier}</a> <span>{scope}</span></h2>'
        f'<p>{escape(row["Requirement"])}</p>'
        f'<p><strong>Acceptance</strong> {escape(row["Acceptance"])}</p>'
        '<dl>'
        f'<div><dt>Profile</dt><dd>{escape(row["Profile"])}</dd></div>'
        f'<div><dt>Verification</dt><dd>{escape(verification["Verification_ID"])} · '
        f'{escape(row["Verification_method"])}</dd></div>'
        f'<div><dt>Applicability</dt><dd>{escape(row["Applicability"])}</dd></div>'
        f'<div><dt>Evidence</dt><dd>{escape(row["Evidence"])}</dd></div>'
        '</dl>'
        f'{refinements}</article>'
    )


def build(output):
    subprocess.run(
        [sys.executable, str(ROOT / "docs/verify_requirements_5.py"), "--require-approved"],
        check=True,
    )
    checkout = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    tag = subprocess.check_output(
        ["git", "rev-parse", f"{TAG}^{{commit}}"], cwd=ROOT, text=True
    ).strip()
    subprocess.run(
        ["git", "diff", "--quiet", tag, "--", str(BASELINE.relative_to(ROOT))],
        cwd=ROOT, check=True,
    )
    catalog = rows("requirements.csv")
    clauses = rows("clauses.csv")
    decisions = json.loads((BASELINE / "approval.json").read_text(encoding="utf-8"))["decision"]
    traces = {row["Requirement_ID"]: row for row in rows("trace.csv")}
    clauses_by_id = defaultdict(list)
    for clause in clauses:
        clauses_by_id[clause["Parent_ID"]].append(clause)
    if {row["Scope"] for row in catalog} != set(SCOPES):
        raise ValueError("the catalog and the portal scope labels differ")
    cards = "\n".join(
        requirement_card(row, clauses_by_id[row["ID"]], traces[row["ID"]]) for row in catalog
    )
    scopes = "".join(f'<option value="{key}">{key} · {value}</option>' for key, value in SCOPES.items())
    release = f"{REPO}/releases/tag/{TAG}"
    source = f"{REPO}/tree/{tag}/docs/requirements/5.0.0"
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy"
        content="default-src 'self'; object-src 'none'; base-uri 'none'">
  <meta name="description" content="Read the signed ZARC automotive engineering requirements.">
  <title>ZARC · Requirements 5.0.0</title>
  <link rel="stylesheet" href="style.css">
  <script defer src="search.js"></script>
</head>
<body>
  <a class="skip" href="#main">Skip to requirements</a>
  <header>
    <div class="wrap">
      <a class="brand" href="./">ZARC</a>
      <nav aria-label="Project">
        <a href="releases.html">Release</a>
        <a href="documentation.html">Documentation</a>
        <a href="{REPO}/tree/{checkout}">Repository</a>
      </nav>
    </div>
  </header>
  <main class="wrap" id="main">
    <section class="intro" aria-labelledby="title">
      <h1 id="title">Requirements 5.0.0</h1>
      <p class="lead">Engineering evidence exchange for automotive suppliers and recipients using
         their existing tools.</p>
      <p><strong>{len(catalog)} requirements</strong> · {len(clauses)} scoped clauses ·
         Internal baseline approved</p>
      <p>{escape(decisions["approval_scope"])}</p>
      <div class="downloads">
        <a href="{release}">Download signed release files</a>
        <a href="{source}">Open controlled register</a>
        <a href="requirements.csv">Download CSV</a>
        <a href="clauses.csv">Download clauses</a>
      </div>
    </section>
    <section class="filters" aria-label="Filter requirements" hidden>
      <label for="query">Search
        <input id="query" type="search" placeholder="ID, keyword, or verification method">
      </label>
      <label for="scope">Scope
        <select id="scope"><option value="">All scopes</option>{scopes}</select>
      </label>
    </section>
    <p id="count" aria-live="polite">{len(catalog)} requirements</p>
    <div class="catalog">{cards}</div>
  </main>
  <footer class="wrap">
    <a href="{REPO}/commit/{checkout}">Site source {checkout[:12]}</a>
    <a href="{REPO}/commit/{tag}">Signed baseline {tag[:12]}</a>
  </footer>
</body>
</html>
"""
    if output.exists() and any(output.iterdir()):
        raise ValueError("use an empty site output directory")
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(html, encoding="utf-8")
    guide = f"{REPO}/blob/{checkout}/docs/engineering-plan.md"
    auxiliary = {
        "requirements.html": ("Requirements catalog",
                              '<p><a href="./">Search all published requirements and clauses</a></p>'),
        "releases.html": ("Requirements release",
                          f'<p><a href="{release}">Requirements 5.0.0 · signed release</a></p>'
                          f'<p><a href="{source}/approval.json">Signed approval</a> · '
                          f'<a href="{source}/manifest.json">Release manifest</a></p>'),
        "documentation.html": ("Project documentation",
                               f'<p><a href="{guide}">H0 engineering plan</a></p>'
                               f'<p><a href="{REPO}/blob/{checkout}/docs/architecture/5.0.0/README.md">'
                               f'System architecture 5.0.0 (draft)</a></p>'
                               f'<p><a href="{source}/README.md">Controlled requirements and scope</a></p>'),
    }
    for name, (title, body) in auxiliary.items():
        page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ZARC · {title}</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <main class="wrap intro">
    <p><a href="./">ZARC requirements</a></p>
    <h1>{title}</h1>
    {body}
    <p><a href="{REPO}/commit/{checkout}">Site source {checkout[:12]}</a></p>
  </main>
</body>
</html>
"""
        (output / name).write_text(page, encoding="utf-8")
    (output / ".nojekyll").touch()
    for name in ("style.css", "search.js"):
        shutil.copyfile(ROOT / "site" / name, output / name)
    for name in ("requirements.csv", "clauses.csv"):
        shutil.copyfile(BASELINE / name, output / name)
    print(f"Built {len(catalog)} requirements and {len(clauses)} scoped clauses at {checkout[:12]}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    try:
        build(parser.parse_args().output.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"requirements portal: {error}\n")
