# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check the public design artifact and complete tracked-file license allocation."""
import argparse
import csv
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import subprocess
import sys
import tomllib
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
AUTHOR = "Drisya Chandrika Surendran"
COPYRIGHT = "2026 Susmith Manalil Radhakrishnan"
MATRIX_SCOPE = "candidate simulator records only; no production target is supported"
MATRIX_KEYS = {"schema", "source", "scope", "production_supported", "records"}
RECORD_KEYS = {
    "board", "features", "limitations", "maintainer", "manifest",
    "manifest_valid", "maturity", "profile", "revision", "soc", "status",
    "target", "toolchain", "validation_error", "zephyr",
}
MANIFEST_FIELDS = (
    "target", "board", "soc", "revision", "zephyr", "toolchain",
    "maintainer", "profile", "maturity", "features", "limitations",
)
FEATURE_KEYS = {"uart", "can", "ipc", "watchdog", "flash", "mcuboot", "pm", "smp", "zbus"}
GITHUB_REPOSITORY = "/zarc-labs/ZARC/"
EXEMPT_LICENSES = {"LICENSE", "LICENSES/MIT.txt", "site/LICENSE", "site/vendor/three/LICENSE"}
SPDX_LICENSE = re.compile(
    r"\bSPDX-License-Identifier:\s*"
    r"([A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?"
    r"(?:\s+(?:AND|OR|WITH)\s+[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?)*)"
    r"(?=\s|\.|;|\*/|-->|$)"
)
SPDX_COPYRIGHT = re.compile(
    r"\bSPDX-FileCopyrightText:\s*([^\r\n*]+?)(?=\s*(?:\*/|-->|$))", re.MULTILINE
)


class PublicationError(ValueError):
    """A publication invariant failed."""


def _require(condition, message):
    if not condition:
        raise PublicationError(message)


def _read_text(path):
    return Path(path).read_text(encoding="utf-8")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(value):
    raise PublicationError(f"non-finite JSON constant {value!r}")


def load_json(path):
    """Load strict JSON, rejecting duplicate keys and NaN/infinity."""
    path = Path(path)
    try:
        return json.loads(
            _read_text(path), object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except PublicationError as exc:
        raise PublicationError(f"{path}: {exc}") from exc
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise PublicationError(f"{path}: invalid JSON: {exc}") from exc


def _repository_path(root, relative, *, base=None, directory=False, canonical=False,
                     label="repository path"):
    """Resolve a path without allowing absolute paths or root escapes."""
    root = Path(root).resolve()
    _require(type(relative) is str and relative, f"{label}: path must be a nonempty string")
    _require("\\" not in relative and "\0" not in relative,
             f"{label}: invalid path separators in {relative!r}")
    pure = PurePosixPath(relative)
    _require(not pure.is_absolute() and not PureWindowsPath(relative).drive,
             f"{label}: absolute paths are not allowed: {relative!r}")
    if canonical:
        _require(pure.as_posix() == relative and all(part not in (".", "..") for part in pure.parts),
                 f"{label}: path is not canonical: {relative!r}")
    try:
        candidate = (Path(base) if base is not None else root).joinpath(*pure.parts).resolve()
    except (OSError, RuntimeError, ValueError) as exc:
        raise PublicationError(f"{label}: cannot resolve {relative!r}: {exc}") from exc
    _require(candidate.is_relative_to(root), f"{label}: path escapes repository root: {relative!r}")
    _require(candidate.is_dir() if directory else candidate.is_file(),
             f"{label}: missing {'directory' if directory else 'file'}: {relative!r}")
    return candidate


def _exact_keys(value, expected, label):
    _require(type(value) is dict, f"{label}: expected an object")
    _require(set(value) == expected,
             f"{label}: expected keys {sorted(expected)}, got {sorted(value)}")


def _nonempty_string(value, label):
    _require(type(value) is str and bool(value.strip()), f"{label}: expected a nonempty string")
    return value


def requirement_count(root):
    """Count unique, nonempty requirement IDs and reject duplicate register rows."""
    path = _repository_path(root, "docs/architecture/12-Requirements-Verification.csv",
                            label="requirements")
    ids = set()
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        _require(reader.fieldnames is not None and "ID" in reader.fieldnames,
                 "requirements: missing ID column")
        for line, row in enumerate(reader, start=2):
            _require(None not in row and all(value is not None for value in row.values()),
                     f"requirements:{line}: malformed CSV row")
            identifier = row["ID"]
            _require(type(identifier) is str and bool(identifier.strip()),
                     f"requirements:{line}: empty requirement ID")
            _require(identifier not in ids, f"requirements:{line}: duplicate requirement ID {identifier!r}")
            ids.add(identifier)
    _require(ids, "requirements: register is empty")
    return len(ids)


class Page(HTMLParser):
    """Collect parsed publication metadata, anchors, and references."""

    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = Path(path)
        self.ids = set()
        self.links = []
        self.hrefs = []
        self.authors = []
        self.license_links = []
        self.head_titles = []
        self.head_descriptions = []
        self.in_head = False
        self.title_parts = None
        self.feed(_read_text(self.path))
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "head":
            self.in_head = True
        elif tag == "body":
            self.in_head = False
        elif self.in_head and tag == "title":
            _require(self.title_parts is None, f"{self.path}: nested HTML page title")
            self.title_parts = []
        elif self.in_head and tag == "meta" and attrs.get("name") == "description":
            self.head_descriptions.append(attrs.get("content"))
        if "id" in attrs:
            identifier = attrs["id"]
            _require(identifier and identifier not in self.ids,
                     f"{self.path}: empty or duplicate HTML id {identifier!r}")
            self.ids.add(identifier)
        if tag == "a" and attrs.get("name"):
            identifier = attrs["name"]
            _require(identifier not in self.ids,
                     f"{self.path}: empty or duplicate HTML anchor {identifier!r}")
            self.ids.add(identifier)
        if tag == "meta" and attrs.get("name") == "author":
            self.authors.append(attrs.get("content"))
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])
                if key == "href":
                    self.hrefs.append(attrs[key])
        if tag == "link" and "license" in attrs.get("rel", "").lower().split():
            self.license_links.append(attrs.get("href"))

    def handle_data(self, data):
        if self.title_parts is not None:
            self.title_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "title" and self.in_head and self.title_parts is not None:
            self.head_titles.append("".join(self.title_parts))
            self.title_parts = None
        elif tag == "head":
            _require(self.title_parts is None, f"{self.path}: unclosed HTML page title")
            self.in_head = False

    handle_startendtag = handle_starttag


def validate_page_branding(path, page, body):
    """Require the canonical branding in document metadata, not SVG labels."""
    project_name = "Zephyr Automotive Real-Time Control"
    titles = page.head_titles
    _require(len(titles) == 1 and project_name in titles[0] and "ZARC" in titles[0],
             f"{path}: canonical ZARC project name missing from title")
    descriptions = page.head_descriptions
    _require(len(descriptions) == 1 and isinstance(descriptions[0], str)
             and f"ZARC ({project_name})" in descriptions[0],
             f"{path}: canonical ZARC project name missing from description")
    _require(body.count(f"<small>{project_name}</small>") == 2,
             f"{path}: canonical ZARC header/footer branding differs")


def validate_current_project_footer(path, body):
    """Distinguish current governance from preserved copyright notices."""
    footers = re.findall(r"<footer\b[^>]*>.*?</footer>", body, flags=re.DOTALL)
    _require(len(footers) == 1, f"{path}: expected one project footer")
    footer = footers[0]
    _require(f"Founder, project owner and maintainer: {AUTHOR}<br>" in footer,
             f"{path}: current project owner attribution differs")
    _require("Open-source project · MIT licensed" in footer,
             f"{path}: missing project license summary")
    _require(COPYRIGHT.split(" ", 1)[1] not in footer,
             f"{path}: historical copyright belongs in linked notices")


def _github_path(target):
    if target.scheme.lower() != "https" or target.netloc.lower() != "github.com":
        return None
    for kind, prefix in (("file", GITHUB_REPOSITORY + "blob/main/"),
                         ("directory", GITHUB_REPOSITORY + "tree/main/")):
        if target.path.startswith(prefix):
            return kind, target.path[len(prefix):]
    return None


def _decode_url_component(value, label):
    try:
        return unquote(value, errors="strict")
    except UnicodeError as exc:
        raise PublicationError(f"{label}: invalid percent-encoded path or anchor: {exc}") from exc


def _markdown_anchors(path):
    """Return GitHub-style ATX heading anchors, ignoring fenced code."""
    anchors = set()
    counts = {}
    fence = None
    for line in _read_text(path).splitlines():
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token[0]
            elif token[0] == fence:
                fence = None
            continue
        if fence is not None:
            continue
        heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not heading:
            continue
        text = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", heading.group(1))
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"[`*_~]", "", text).lower()
        slug = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).replace(" ", "-")
        occurrence = counts.get(slug, 0)
        counts[slug] = occurrence + 1
        anchors.add(slug if occurrence == 0 else f"{slug}-{occurrence}")
    return anchors


def _document_anchors(path, pages):
    if path in pages:
        return pages[path].ids
    suffix = path.suffix.lower()
    if suffix == ".html":
        return Page(path).ids
    if suffix == ".md":
        return _markdown_anchors(path)
    if suffix == ".svg":
        root = ElementTree.parse(path).getroot()
        return {node.get("id") for node in root.iter() if node.get("id")}
    return None


def _check_anchor(root, source, link, target, destination, pages):
    if not target.fragment:
        return
    fragment = _decode_url_component(target.fragment, f"{source}: {link}")
    anchors = _document_anchors(destination, pages)
    if anchors is not None:
        _require(fragment in anchors, f"{source}: missing anchor {fragment!r} in {link}")


def _html_destination(root, source, link, pages):
    try:
        target = urlsplit(link)
    except ValueError as exc:
        raise PublicationError(f"{source}: malformed link {link!r}: {exc}") from exc
    if target.scheme or target.netloc:
        _require(target.scheme.lower() != "file", f"{source}: file URL is not allowed: {link}")
        github = _github_path(target)
        if github is None:
            return None
        kind, relative = github
        destination = _repository_path(
            root, _decode_url_component(relative, f"{source}: {link}"),
            directory=kind == "directory", canonical=True, label=f"{source}: GitHub link",
        )
        _check_anchor(root, source, link, target, destination, pages)
        return None
    relative = _decode_url_component(target.path, f"{source}: {link}")
    destination = source if not relative else _repository_path(
        root, relative, base=source.parent, label=f"{source}: local link",
    )
    _check_anchor(root, source, link, target, destination, pages)
    return destination


def validate_pages(root, mission, count):
    """Validate parsed HTML metadata, root-contained links, and anchors."""
    site = _repository_path(root, "site", directory=True, label="site")
    paths = sorted(site.rglob("*.html"))
    _require(paths, "site: no HTML pages found")
    pages = {}
    for path in paths:
        resolved = _repository_path(root, path.relative_to(root).as_posix(), label="HTML page")
        pages[resolved] = Page(resolved)
    site_license = _repository_path(root, "site/LICENSE", label="site license")
    site_notice = _repository_path(root, "site/NOTICE.txt", label="site notice")
    for path, page in pages.items():
        body = _read_text(path)
        validate_page_branding(path, page, body)
        validate_current_project_footer(path, body)
        _require(page.authors == [AUTHOR], f"{path}: parsed author metadata differs")
        _require(mission in body, f"{path}: mission statement missing")
        _require(f"{count}-requirement Z12 specification" in body,
                 f"{path}: requirement count differs")
        _require(not re.search(
            r"\b(?:CAND-0[12]|candidate-5|INCREMENT\.md|Repository evidence includes)\b", body
        ), f"{path}: stale publication marker found")
        local_destinations = set()
        for link in page.links:
            destination = _html_destination(root, path, link, pages)
            if destination is not None:
                local_destinations.add(destination)
        _require(len(page.license_links) == 1, f"{path}: expected one parsed license link")
        for link in page.license_links:
            _require(type(link) is str, f"{path}: license link has no href")
            try:
                target = urlsplit(link)
            except ValueError as exc:
                raise PublicationError(f"{path}: malformed license link: {exc}") from exc
            _require(not target.scheme and not target.netloc and not target.query,
                     f"{path}: license link must be local: {link}")
            destination = _repository_path(root, _decode_url_component(target.path, link),
                                           base=path.parent, label=f"{path}: license link")
            _require(destination == site_license, f"{path}: license link does not target site/LICENSE")
        _require(site_notice in local_destinations, f"{path}: parsed NOTICE.txt link missing")
    home = _repository_path(root, "site/index.html", label="home page")
    _require(f"<strong>{count}</strong><span>Specified requirements" in _read_text(home),
             "site/index.html: displayed unique requirement count differs")
    return pages


def _spdx_values(text):
    licenses = [match.group(1).strip() for match in SPDX_LICENSE.finditer(text)]
    copyrights = [match.group(1).strip() for match in SPDX_COPYRIGHT.finditer(text)]
    return licenses, copyrights


def _validate_inline_spdx(text, label, expected_copyright):
    licenses, copyrights = _spdx_values(text)
    _require(len(licenses) <= 1, f"{label}: multiple SPDX license declarations")
    _require(not licenses or licenses == ["MIT"], f"{label}: SPDX license is not MIT: {licenses}")
    _require(set(copyrights) <= {expected_copyright},
             f"{label}: SPDX copyright differs from REUSE allocation: {copyrights}")


def validate_svg(root):
    """Validate SVG structure, parsed metadata, IDs, and SPDX declarations."""
    site = _repository_path(root, "site", directory=True, label="site")
    for path in sorted(site.rglob("*.svg")):
        _repository_path(root, path.relative_to(root).as_posix(), label="SVG")
        try:
            document = ElementTree.parse(path).getroot()
        except ElementTree.ParseError as exc:
            raise PublicationError(f"{path}: invalid SVG: {exc}") from exc
        _require(document.tag.rsplit("}", 1)[-1] == "svg", f"{path}: root element is not svg")
        ids = [node.get("id") for node in document.iter() if node.get("id") is not None]
        _require(len(ids) == len(set(ids)), f"{path}: duplicate SVG id")
        metadata = " ".join(
            "".join(node.itertext()) for node in document.iter()
            if node.tag.rsplit("}", 1)[-1] == "metadata"
        )
        _require(re.search(rf"Copyright \(c\) {re.escape(COPYRIGHT)};", metadata),
                 f"{path}: parsed SVG copyright metadata missing")
        _validate_inline_spdx(_read_text(path), path, COPYRIGHT)


def validate_css(root):
    """Validate root-contained local CSS url() references."""
    site = _repository_path(root, "site", directory=True, label="site")
    pattern = re.compile(r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^)]*?))\s*\)", re.IGNORECASE)
    for path in sorted(site.rglob("*.css")):
        _repository_path(root, path.relative_to(root).as_posix(), label="CSS")
        text = re.sub(r"/\*.*?\*/", "", _read_text(path), flags=re.DOTALL)
        for match in pattern.finditer(text):
            reference = next(value for value in match.groups() if value is not None).strip()
            try:
                target = urlsplit(reference)
            except ValueError as exc:
                raise PublicationError(f"{path}: malformed CSS URL {reference!r}: {exc}") from exc
            if target.scheme or target.netloc:
                _require(target.scheme.lower() != "file", f"{path}: file URL is not allowed: {reference}")
                continue
            if target.path:
                _repository_path(root, _decode_url_component(target.path, reference),
                                 base=path.parent, label=f"{path}: CSS URL")


def _normalized_text(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def validate_licenses(root):
    """Check exact MIT license bodies, attribution, and the published copy."""
    root_path = _repository_path(root, "LICENSE", label="project license")
    site_path = _repository_path(root, "site/LICENSE", label="site license")
    template_path = _repository_path(root, "LICENSES/MIT.txt", label="MIT template")
    vendor_path = _repository_path(root, "site/vendor/three/LICENSE", label="three.js license")
    root_text = _read_text(root_path)
    _require(root_text == _read_text(site_path), "site/LICENSE: published license differs from root LICENSE")
    template = _normalized_text(_read_text(template_path))
    expected = template.replace("<year> <copyright holders>", COPYRIGHT)
    _require(_normalized_text(root_text) == expected,
             "LICENSE: text or copyright differs from the canonical MIT license")
    vendor = _normalized_text(_read_text(vendor_path)).replace("©", "(c)")
    vendor_expected = template.replace("MIT License", "The MIT License", 1).replace(
        "<year> <copyright holders>", "2010-2025 three.js authors"
    )
    # The upstream MIT text wraps differently from the SPDX template.
    _require(vendor.split() == vendor_expected.split(),
             "site/vendor/three/LICENSE: text or attribution differs from the MIT license")
    notice = set(_read_text(_repository_path(root, "site/NOTICE.txt", label="site notice")).splitlines())
    _require(f"Copyright (c) {COPYRIGHT}" in notice, "site/NOTICE.txt: project copyright line missing")
    _require("First-party software, documentation and original illustrations: MIT; see LICENSE." in notice,
             "site/NOTICE.txt: first-party MIT notice missing")
    _require("Earlier site versions bundled Three.js r180 and OrbitControls: Copyright © 2010-2025 "
             "three.js authors, MIT; see vendor/three/LICENSE and vendor/three/README.md." in notice,
             "site/NOTICE.txt: three.js attribution notice missing")


def validate_support_matrix(root):
    """Validate the exact public schema and every field against its source manifest."""
    matrix_path = _repository_path(root, "site/support-matrix.json", label="support matrix")
    matrix = load_json(matrix_path)
    _exact_keys(matrix, MATRIX_KEYS, "support matrix")
    _require(type(matrix["schema"]) is int and matrix["schema"] == 1,
             "support matrix: schema must be integer 1")
    _require(matrix["source"] == "config/targets/*.json", "support matrix: source glob differs")
    _require(matrix["scope"] == MATRIX_SCOPE, "support matrix: candidate-only scope differs")
    _require(type(matrix["production_supported"]) is list and not matrix["production_supported"],
             "support matrix: production support must be an empty list")
    records = matrix["records"]
    _require(type(records) is list and len(records) == 4,
             "support matrix: expected exactly four candidate records")
    targets = set()
    manifests = set()
    for index, record in enumerate(records):
        label = f"support matrix record {index}"
        _exact_keys(record, RECORD_KEYS, label)
        for field in ("board", "maintainer", "maturity", "profile", "revision", "soc",
                      "status", "target", "toolchain", "zephyr"):
            _nonempty_string(record[field], f"{label}.{field}")
        _require(type(record["manifest_valid"]) is bool and record["manifest_valid"],
                 f"{label}: manifest_valid must be true")
        _require(record["validation_error"] is None, f"{label}: validation_error must be null")
        _require(record["status"] == record["maturity"] == "CANDIDATE",
                 f"{label}: status and maturity must be CANDIDATE")
        # Historical manifest attribution is checked against the exact source below.
        # The current website author is a separate governance field.
        _exact_keys(record["features"], FEATURE_KEYS, f"{label}.features")
        _require(all(type(value) is bool for value in record["features"].values()),
                 f"{label}: feature values must be booleans")
        _require(type(record["limitations"]) is list and record["limitations"] and
                 all(type(value) is str and value.strip() for value in record["limitations"]),
                 f"{label}: limitations must be a nonempty list of strings")
        manifest_name = _nonempty_string(record["manifest"], f"{label}.manifest")
        manifest_relative = PurePosixPath(manifest_name)
        _require(manifest_relative.parent.as_posix() == "config/targets" and
                 manifest_relative.suffix == ".json", f"{label}: manifest is not a target JSON path")
        manifest_path = _repository_path(root, manifest_name, canonical=True,
                                         label=f"{label}: manifest")
        _require(manifest_name not in manifests, f"{label}: duplicate manifest {manifest_name!r}")
        _require(record["target"] not in targets, f"{label}: duplicate target {record['target']!r}")
        manifests.add(manifest_name)
        targets.add(record["target"])
        source = load_json(manifest_path)
        _require(type(source) is dict, f"{manifest_name}: manifest must be an object")
        for field in MANIFEST_FIELDS:
            _require(field in source, f"{manifest_name}: missing source field {field}")
            _require(record[field] == source[field], f"{manifest_name}: source field {field} differs")
        _require(source["maturity"] == "CANDIDATE", f"{manifest_name}: source is not CANDIDATE")
    source_paths = sorted((root / "config/targets").glob("*.json"))
    expected_manifests = set()
    for path in source_paths:
        resolved = _repository_path(root, path.relative_to(root).as_posix(),
                                    canonical=True, label="target manifest")
        expected_manifests.add(resolved.relative_to(root).as_posix())
    _require(manifests == expected_manifests,
             f"support matrix: records do not exactly cover source manifests; "
             f"missing={sorted(expected_manifests - manifests)}, extra={sorted(manifests - expected_manifests)}")
    return records


def validate_reuse(root):
    """Validate unique, contained, exact tracked-file REUSE allocations and SPDX tags."""
    config_path = _repository_path(root, "REUSE.toml", label="REUSE configuration")
    try:
        config = tomllib.loads(_read_text(config_path))
    except tomllib.TOMLDecodeError as exc:
        raise PublicationError(f"{config_path}: invalid TOML: {exc}") from exc
    _require(type(config) is dict, "REUSE.toml: expected a table")
    for key in ("version", "annotations"):
        _require(key in config, f"REUSE.toml: missing {key}")
    _require(type(config["version"]) is int and config["version"] == 1,
             "REUSE.toml: version must be integer 1")
    _require(type(config["annotations"]) is list and config["annotations"],
             "REUSE.toml: annotations must be a nonempty list")
    covered = {}
    resolved_paths = set()
    for index, entry in enumerate(config["annotations"]):
        label = f"REUSE annotation {index}"
        _require(type(entry) is dict, f"{label}: expected a table")
        for key in ("path", "precedence", "SPDX-FileCopyrightText", "SPDX-License-Identifier"):
            _require(key in entry, f"{label}: missing {key}")
        _require(entry["precedence"] == "aggregate", f"{label}: precedence must be aggregate")
        _require(entry["SPDX-License-Identifier"] == "MIT", f"{label}: SPDX license must be MIT")
        copyright_text = _nonempty_string(entry["SPDX-FileCopyrightText"], f"{label}: copyright")
        _require(type(entry["path"]) is list and entry["path"], f"{label}: path must be a nonempty list")
        for relative in entry["path"]:
            path = _repository_path(root, relative, canonical=True, label=f"{label}: allocation")
            normalized = path.relative_to(root).as_posix()
            _require(relative not in covered and normalized not in resolved_paths,
                     f"REUSE.toml: duplicate allocation for {relative!r}")
            vendor = normalized.startswith("site/vendor/three/") and normalized != "site/vendor/three/README.md"
            expected_copyright = "2010-2025 three.js authors" if vendor else COPYRIGHT
            _require(copyright_text == expected_copyright,
                     f"{normalized}: REUSE copyright attribution differs")
            _validate_inline_spdx(_read_text(path), normalized, expected_copyright)
            covered[relative] = copyright_text
            resolved_paths.add(normalized)
    for relative in EXEMPT_LICENSES:
        _repository_path(root, relative, canonical=True, label="license exemption")
    try:
        output = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
        tracked = set(output.decode("utf-8").split("\0")) - {""}
    except (OSError, subprocess.CalledProcessError, UnicodeError) as exc:
        raise PublicationError(f"cannot enumerate tracked files: {exc}") from exc
    required = tracked - EXEMPT_LICENSES
    _require(required == set(covered),
             f"REUSE.toml: tracked allocation mismatch; missing={sorted(required - set(covered))}, "
             f"extra={sorted(set(covered) - required)}")
    return covered


def validate_renderers(root):
    """Run the existing JavaScript syntax checks and renderer fixtures."""
    for script in ("site/assets/js/sedan.js", "site/telemetry.js", "site/support-matrix.js"):
        _repository_path(root, script, label="renderer script")
        try:
            subprocess.run(["node", "--check", script], cwd=root, check=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise PublicationError(f"renderer syntax check failed for {script}: {exc}") from exc
    for renderer in ("sedan", "telemetry", "support_matrix"):
        script = f"tests/renderers/{renderer}_renderer_test.cjs"
        _repository_path(root, script, label="renderer fixture")
        try:
            subprocess.run(["node", script], cwd=root, check=True)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise PublicationError(f"renderer fixture failed for {script}: {exc}") from exc


class _PrototypeTableRows(HTMLParser):
    """Read plain-text table cells without depending on HTML entity spelling."""

    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.cell = None
        self.feed(_read_text(path))
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append("".join(self.cell).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(tuple(self.row))
            self.row = None


def validate_prototype_tables(root):
    """Keep the read-only sponsor index synchronized with its canonical inputs."""
    page = _repository_path(root, "site/prototype.html", label="prototype page")
    rows = _PrototypeTableRows(page).rows
    requirement_path = _repository_path(
        root, "docs/architecture/12-Requirements-Verification.csv",
        label="prototype requirements")
    bom_path = _repository_path(
        root, "docs/architecture/24-Reference-Prototype-BOM.csv",
        label="prototype bill of materials")
    with requirement_path.open(encoding="utf-8", newline="") as stream:
        expected_requirements = [
            (f"{r['ID']} · {r['Gate']}", r["Requirement"],
             f"{r['Method']} — {r['Acceptance']}")
            for r in csv.DictReader(stream, strict=True)
        ]
    with bom_path.open(encoding="utf-8", newline="") as stream:
        expected_bom = [
            (f"{r['ID']} · {r['Item']}",
             f"{r['Quantity']} × €{r['Estimated_unit_EUR']} = €{r['Estimated_total_EUR']}",
             r["Use"], r["Procurement_check"])
            for r in csv.DictReader(stream, strict=True)
        ]
    actual_requirements = [r for r in rows if r and r[0].startswith("ZARC-")]
    actual_bom = [r for r in rows if r and re.match(r"^B\d{2} · ", r[0])]
    for label, actual, expected in (
        ("requirements", actual_requirements, expected_requirements),
        ("BOM", actual_bom, expected_bom),
    ):
        _require(len(actual) == len(expected) and sorted(actual) == sorted(expected),
                 f"prototype {label}: published rows differ from canonical source")
    return {"requirements": len(actual_requirements), "bom": len(actual_bom)}


def validate_sponsorship_budget(root):
    """Protect the approved public funding proposal against silent amount drift."""
    path = _repository_path(root, "site/partnerships.html", label="sponsorship page")
    rows = _PrototypeTableRows(path).rows
    expected = [
        ("Allocation", "Annual target"),
        ("Founder and maintainer compensation", "€84,000"),
        ("Hardware and laboratory equipment", "€12,000"),
        ("Independent testing and verification", "€12,000"),
        ("Infrastructure and administration", "€6,000"),
        ("Project reserves", "€6,000"),
        ("Total annual target", "€120,000"),
        ("Recognition tier", "Suggested monthly contribution"),
        ("Community Supporter", "€10"),
        ("Developer Supporter", "€50"),
        ("Project Patron", "€100"),
        ("Bronze Sponsor", "€500"),
        ("Silver Sponsor", "€1,000"),
        ("Gold Sponsor", "€2,500"),
        ("Platinum Sponsor", "€5,000"),
        ("Principal Sponsor", "€10,000+"),
        ("Planning milestone", "Monthly funding target"),
        ("Initial maintainer support", "€1,000"),
        ("Meaningful living-expense support", "€3,000"),
        ("Sustainable maintainer funding", "€5,000"),
        ("Full-time maintainer funding", "€7,000"),
        ("Complete project sustainability", "€10,000"),
    ]
    _require(rows == expected, "sponsorship budget, tiers or milestones differ from proposal")
    body = _read_text(path)
    for marker in ('id="sustainability"', "€120,000 annual sponsorship objective",
                   "€7,000 monthly gross maintainer compensation target",
                   "not secured income", "No verified funding total is published here",
                   "No tier purchases commercial services"):
        _require(marker in body, f"sponsorship disclosure missing: {marker}")


def validate(root=ROOT, renderers=False):
    """Validate publication artifacts and return deterministic counts."""
    root = Path(root).resolve()
    _require(root.is_dir(), f"repository root is not a directory: {root}")
    strategy = _repository_path(root, "docs/architecture/01-Executive-Strategy.md", label="strategy")
    missions = re.findall(r"(?m)^ZARC shall provide .+$", _read_text(strategy))
    _require(len(missions) == 1, "strategy: expected exactly one mission statement")
    requirements = requirement_count(root)
    pages = validate_pages(root, missions[0], requirements)
    validate_prototype_tables(root)
    validate_sponsorship_budget(root)
    validate_svg(root)
    validate_css(root)
    validate_licenses(root)
    records = validate_support_matrix(root)
    allocations = validate_reuse(root)
    if renderers:
        validate_renderers(root)
    return {"pages": len(pages), "requirements": requirements,
            "records": len(records), "allocations": len(allocations)}


def _pass_line(counts):
    return (f"PASS: {counts['pages']} pages, SVG/links/anchors, "
            f"{counts['records']} candidate records, {counts['allocations']} license allocations")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--renderers", action="store_true",
                        help="also run JavaScript syntax checks and renderer fixtures with Node.js")
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="repository root to validate (default: this checkout)")
    args = parser.parse_args(argv)
    try:
        counts = validate(args.root)
        print(_pass_line(counts))
        if args.renderers:
            validate_renderers(args.root)
    except (PublicationError, OSError, UnicodeError, csv.Error,
            ElementTree.ParseError, subprocess.CalledProcessError) as exc:
        print(f"publication validation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
