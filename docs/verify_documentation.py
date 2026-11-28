# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check Markdown tables, repository links and Mermaid atlas consistency."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ARCH = ROOT / "docs/architecture"
documents = sorted({ROOT / "README.md", ROOT / "CONTRIBUTING.md",
                    ROOT / "AUTHORS.md", ROOT / "THIRD_PARTY_NOTICES.md",
                    *ROOT.glob("docs/**/*.md"), *ROOT.glob("platform/**/*.md")})
tables = links = 0


def anchors(path):
    text = path.read_text(encoding="utf-8")
    result = set(re.findall(r'<a id="([^"]+)">', text))
    counts = {}
    for heading in re.findall(r"(?m)^#{1,6} (.+)$", text):
        slug = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        index = counts.get(slug, 0)
        counts[slug] = index + 1
        result.add(f"{slug}-{index}" if index else slug)
    return result


for document in documents:
    text = document.read_text(encoding="utf-8")
    assert "\ufffd" not in text, document
    prose = re.sub(r"(?ms)^\s*```[^\n]*\n.*?^\s*```[^\S\n]*$", "", text)
    for match in re.finditer(r"(?m)(?:^\|[^\n]*\n?)+", prose):
        rows = match[0].splitlines()
        assert len(rows) >= 2 and re.fullmatch(r"\|(?:\s*:?-{3,}:?\s*\|)+", rows[1]), document
        assert len({len(re.split(r"(?<!\\)\|", row)) for row in rows}) == 1, document
        tables += 1
    for match in re.finditer(r"\[[^\]\n]+\]\(([^)\s]+)\)", prose):
        target = urlsplit(match[1])
        if target.scheme or target.netloc:
            prefix = "https://github.com/susmithmrm/ZARC/"
            if not match[1].startswith(prefix + "blob/main/") and not match[1].startswith(prefix + "tree/main/"):
                continue
            path = target.path.split("/main/", 1)[1]
            destination = ROOT / unquote(path)
        else:
            destination = document if not target.path else document.parent / unquote(target.path)
        assert destination.exists(), (document, match[1])
        if target.fragment and destination.suffix == ".md":
            assert unquote(target.fragment) in anchors(destination), (document, match[1])
        links += 1

atlas = (ARCH / "diagrams/README.md").read_text(encoding="utf-8")
blocks = re.findall(r"\[Editable Mermaid source\]\((D\d{2}\.mmd)\)\n\n```mermaid\n(.*?)\n```", atlas, re.S)
files = {path.name for path in (ARCH / "diagrams").glob("*.mmd")}
assert files and len(blocks) == len(files) and {name for name, _ in blocks} == files
for name, body in blocks:
    assert body == (ARCH / "diagrams" / name).read_text(encoding="utf-8").strip(), name
print(f"PASS: {len(documents)} documents, {tables} tables, {links} links, {len(files)} synchronized diagrams")
