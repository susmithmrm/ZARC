# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Validate Markdown tables, repository links, anchors and Mermaid atlas files.

Importing this module has no filesystem side effects.  ``validate`` performs the
checks and returns counts; the command-line entry point reports the same PASS
summary as the original validator.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import html
import hashlib
from pathlib import Path, PureWindowsPath
import re
import sys
import subprocess
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
GITHUB_PREFIX = "https://github.com/zarc-labs/ZARC/"
REQUIRED_DOCUMENTS = (
    "README.md",
    "CONTRIBUTING.md",
    "AUTHORS.md",
    "THIRD_PARTY_NOTICES.md",
)

_FENCE_OPEN = re.compile(r" {0,3}(`{3,}|~{3,})([^\n]*)(?:\n|$)")
_ATX_HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*))?$")
_SETEXT_HEADING = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
_EXPLICIT_ANCHOR = re.compile(
    r"<a\s+[^>]*\bid\s*=\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s>]+))[^>]*>",
    re.IGNORECASE,
)
_REFERENCE_DEFINITION = re.compile(
    r"^ {0,3}\[((?:\\.|[^\]\\])+)\]:[ \t]*(.*)$"
)
_LINK_TITLE = re.compile(
    r"(?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|\((?:\\.|[^)\\])*\))\Z",
    re.DOTALL,
)
_MARKDOWN_ESCAPE = re.compile(r"\\([!\"#$%&'()*+,\-./:;<=>?@\[\\\]^_`{|}~])")
_WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:")
_DIAGRAM_NAME = re.compile(r"D\d{2}\.mmd\Z")


class DocumentationError(ValueError):
    """A documentation validation failure that remains active under ``-O``."""


@dataclass(frozen=True)
class ValidationCounts:
    documents: int
    tables: int
    links: int
    diagrams: int


@dataclass(frozen=True)
class FenceBlock:
    info: str
    start: int
    content_start: int
    content_end: int
    end: int
    closed: bool


@dataclass(frozen=True)
class MarkdownLink:
    target: str
    line: int
    start: int
    end: int
    label: str


def _location(path: Path, root: Path | None, line: int | None = None) -> str:
    try:
        name = path.resolve().relative_to(root.resolve()).as_posix() if root else str(path)
    except (OSError, ValueError):
        name = str(path)
    return f"{name}:{line}" if line is not None else name


def _fail(path: Path, root: Path | None, line: int | None, message: str) -> None:
    raise DocumentationError(f"{_location(path, root, line)}: {message}")


def _repository_root(root: Path | str) -> Path:
    try:
        resolved = Path(root).expanduser().resolve()
    except (OSError, RuntimeError, TypeError, ValueError) as error:
        raise DocumentationError(f"invalid repository root {root!s}: {error}") from error
    if not resolved.is_dir():
        raise DocumentationError(f"repository root is not a directory: {resolved}")
    return resolved


def _contained_path(path: Path, root: Path, document: Path | None = None,
                    line: int | None = None) -> Path:
    try:
        resolved = path.resolve()
        resolved.relative_to(root)
    except (OSError, RuntimeError, ValueError) as error:
        _fail(document or path, root, line, f"path escapes repository root: {path}")
    return resolved


def _resolve_local_path(raw_path: str, base: Path, root: Path,
                        document: Path, line: int) -> Path:
    normalized = raw_path.replace("\\", "/")
    windows_path = PureWindowsPath(raw_path)
    if not normalized:
        return _contained_path(base, root, document, line)
    if (normalized.startswith("/") or windows_path.is_absolute()
            or windows_path.drive or _WINDOWS_DRIVE.match(normalized)):
        _fail(document, root, line, f"absolute local path is not allowed: {raw_path!r}")
    try:
        candidate = base / normalized
        resolved = candidate.resolve()
        resolved.relative_to(root)
    except (OSError, RuntimeError, ValueError) as error:
        _fail(document, root, line, f"path escapes repository root: {raw_path!r}")
    return resolved


def _read_text(path: Path, root: Path | None = None) -> str:
    if root is not None:
        path = _contained_path(path, root)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        _fail(path, root, None, f"cannot read UTF-8 file: {error}")
    if "\ufffd" in text:
        _fail(path, root, None, "contains a Unicode replacement character")
    return text


def discover_documents(root: Path | str = ROOT) -> list[Path]:
    """Return the fixed document inventory, constrained to ``root``."""
    root = _repository_root(root)
    candidates = {root / name for name in REQUIRED_DOCUMENTS}
    candidates.update(root.glob("docs/**/*.md"))
    candidates.update(root.glob("platform/**/*.md"))
    documents = []
    for candidate in sorted(candidates):
        path = _contained_path(candidate, root)
        if not path.is_file():
            _fail(candidate, root, None, "required Markdown document is missing")
        documents.append(path)
    return documents


def _mask_range(characters: list[str], start: int, end: int) -> None:
    for index in range(start, end):
        if characters[index] not in "\n":
            characters[index] = " "


def _scan_markdown(text: str, document: Path,
                   mask_inline_code: bool = True) -> tuple[str, list[FenceBlock]]:
    """Mask comments/code and collect fences without regex-only block parsing.

    Offsets and newlines are preserved so table, link and heading diagnostics
    still refer to the source lines.  Code spans may cross lines; an unmatched
    backtick run remains literal, as in Markdown.
    """
    characters = list(text)
    fences: list[FenceBlock] = []
    index = 0

    while index < len(text):
        at_line_start = index == 0 or text[index - 1] == "\n"
        if at_line_start:
            opening = _FENCE_OPEN.match(text, index)
            if opening and not (opening.group(1).startswith("`") and "`" in opening.group(2)):
                run = opening.group(1)
                marker = run[0]
                closing = re.compile(
                    r" {0,3}" + re.escape(marker) + "{" + str(len(run)) + r",}[ \t]*(?:\n|$)"
                )
                content_start = opening.end()
                _mask_range(characters, index, content_start)
                cursor = content_start
                block_end = len(text)
                closed = False
                while cursor < len(text):
                    close = closing.match(text, cursor)
                    if close:
                        block_end = close.end()
                        _mask_range(characters, cursor, block_end)
                        closed = True
                        break
                    newline = text.find("\n", cursor)
                    line_end = len(text) if newline < 0 else newline + 1
                    _mask_range(characters, cursor, line_end)
                    cursor = line_end
                if not closed:
                    _mask_range(characters, cursor, len(text))
                fences.append(FenceBlock(
                    opening.group(2), index, content_start, cursor, block_end, closed,
                ))
                index = block_end
                continue

        if text.startswith("<!--", index):
            comment_end = text.find("-->", index + 4)
            comment_end = len(text) if comment_end < 0 else comment_end + 3
            _mask_range(characters, index, comment_end)
            index = comment_end
            continue
        if text[index] == "\\" and index + 1 < len(text):
            index += 2
            continue
        if text[index] == "`":
            run_end = index + 1
            while run_end < len(text) and text[run_end] == "`":
                run_end += 1
            run_length = run_end - index
            search = run_end
            close_end = None
            while search < len(text):
                tick = text.find("`", search)
                if tick < 0:
                    break
                candidate_end = tick + 1
                while candidate_end < len(text) and text[candidate_end] == "`":
                    candidate_end += 1
                if candidate_end - tick == run_length:
                    close_end = candidate_end
                    break
                search = candidate_end
            if close_end is not None:
                if mask_inline_code:
                    _mask_range(characters, index, close_end)
                index = close_end
                continue
            index = run_end
            continue
        index += 1

    return "".join(characters), fences


def _split_table_row(row: str) -> list[str]:
    cells: list[str] = []
    start = 0
    index = 0
    while index < len(row):
        if row[index] == "\\":
            index += 2
            continue
        if row[index] == "|":
            cells.append(row[start:index])
            start = index + 1
        index += 1
    cells.append(row[start:])
    return cells


def validate_tables(prose: str, document: Path, root: Path | None = None) -> int:
    """Validate contiguous leading-pipe Markdown tables and return their count."""
    lines = prose.splitlines()
    count = 0
    index = 0
    while index < len(lines):
        if not re.match(r"^ {0,3}\|", lines[index]):
            index += 1
            continue
        start = index
        while index < len(lines) and re.match(r"^ {0,3}\|", lines[index]):
            index += 1
        rows = lines[start:index]
        first_line = start + 1
        if len(rows) < 2:
            _fail(document, root, first_line, "table must have a header and delimiter row")
        split_rows = [_split_table_row(row.strip()) for row in rows]
        widths = {len(cells) for cells in split_rows}
        if len(widths) != 1:
            _fail(document, root, first_line, "table rows have different column counts")
        if any(len(cells) < 3 or cells[0] or cells[-1] for cells in split_rows):
            _fail(document, root, first_line, "table rows must have unescaped outer pipes")
        delimiters = [cell.strip() for cell in split_rows[1][1:-1]]
        if not delimiters or any(not re.fullmatch(r":?-{3,}:?", cell) for cell in delimiters):
            _fail(document, root, first_line + 1, "malformed table delimiter row")
        count += 1
    return count


def _unescape_markdown(value: str) -> str:
    return html.unescape(_MARKDOWN_ESCAPE.sub(r"\1", value))


def _normalize_reference(label: str) -> str:
    return " ".join(_unescape_markdown(label).split()).casefold()


def _parse_destination(value: str, document: Path, root: Path | None,
                       line: int) -> str:
    value = value.strip()
    if not value:
        return ""
    if value[0] in "\"'(" and _LINK_TITLE.fullmatch(value):
        return ""
    if value.startswith("<"):
        index = 1
        while index < len(value):
            if value[index] == "\\" and index + 1 < len(value):
                index += 2
                continue
            if value[index] == ">":
                destination = value[1:index]
                title = value[index + 1:].strip()
                if title and not _LINK_TITLE.fullmatch(title):
                    _fail(document, root, line, "malformed link title")
                return _unescape_markdown(destination)
            index += 1
        _fail(document, root, line, "unterminated angle-bracket link destination")
    index = 0
    while index < len(value):
        if value[index] == "\\" and index + 1 < len(value):
            index += 2
            continue
        if value[index].isspace():
            break
        index += 1
    destination = value[:index]
    title = value[index:].strip()
    if title and not _LINK_TITLE.fullmatch(title):
        _fail(document, root, line, "malformed link title")
    return _unescape_markdown(destination)


def _reference_definitions(prose: str, document: Path,
                           root: Path | None) -> tuple[dict[str, str], str]:
    definitions: dict[str, str] = {}
    characters = list(prose)
    offset = 0
    for line in prose.splitlines(keepends=True):
        content = line.rstrip("\n")
        match = _REFERENCE_DEFINITION.match(content)
        line_number = prose.count("\n", 0, offset) + 1
        if match:
            label = _normalize_reference(match.group(1))
            if not label:
                _fail(document, root, line_number, "empty link reference label")
            destination = _parse_destination(match.group(2), document, root, line_number)
            definitions.setdefault(label, destination)
            _mask_range(characters, offset, offset + len(content))
        offset += len(line)
    return definitions, "".join(characters)


def _closing_bracket(text: str, start: int) -> int | None:
    depth = 0
    index = start
    while index < len(text):
        if text[index] == "\\" and index + 1 < len(text):
            index += 2
            continue
        if text[index] == "[":
            depth += 1
        elif text[index] == "]":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None


def _closing_parenthesis(text: str, start: int) -> int | None:
    depth = 1
    quote = None
    angle = False
    index = start + 1
    while index < len(text):
        character = text[index]
        if character == "\\" and index + 1 < len(text):
            index += 2
            continue
        if angle:
            if character == ">":
                angle = False
        elif quote:
            if character == quote:
                quote = None
        elif character == "<":
            angle = True
        elif character in "\"'":
            quote = character
        elif character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None


def iter_markdown_links(prose: str, document: Path,
                        root: Path | None = None) -> list[MarkdownLink]:
    """Return inline, full, collapsed and shortcut Markdown links."""
    references, link_prose = _reference_definitions(prose, document, root)
    links: list[MarkdownLink] = []
    index = 0
    while index < len(link_prose):
        if link_prose[index] == "\\" and index + 1 < len(link_prose):
            index += 2
            continue
        if link_prose[index] != "[":
            index += 1
            continue
        close = _closing_bracket(link_prose, index)
        if close is None:
            index += 1
            continue
        label = link_prose[index + 1:close]
        line = link_prose.count("\n", 0, index) + 1
        following = close + 1
        if following < len(link_prose) and link_prose[following] == "(":
            end = _closing_parenthesis(link_prose, following)
            if end is None:
                _fail(document, root, line, "unterminated inline link")
            target = _parse_destination(
                link_prose[following + 1:end], document, root, line,
            )
            links.append(MarkdownLink(target, line, index, end + 1, label))
            index = end + 1
            continue
        if following < len(link_prose) and link_prose[following] == "[":
            reference_end = _closing_bracket(link_prose, following)
            if reference_end is None:
                _fail(document, root, line, "unterminated reference link")
            reference_label = link_prose[following + 1:reference_end] or label
            key = _normalize_reference(reference_label)
            if key not in references:
                _fail(document, root, line, f"undefined link reference: {reference_label!r}")
            links.append(MarkdownLink(
                references[key], line, index, reference_end + 1, label,
            ))
            index = reference_end + 1
            continue
        key = _normalize_reference(label)
        if key in references:
            links.append(MarkdownLink(references[key], line, index, close + 1, label))
        index = close + 1
    return links


def _slugify_heading(heading: str) -> str:
    value = _unescape_markdown(heading)
    value = re.sub(r"<[^>]*>", "", value)
    value = re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"!?\[([^\]]+)\]\[[^\]]*\]", r"\1", value)
    value = value.replace("`", "").lower()
    value = re.sub(r"[^\w\- \t]", "", value)
    return re.sub(r"\s", "-", value)


def _collect_anchors(text: str, document: Path, root: Path | None,
                     prose: str | None = None) -> set[str]:
    if prose is None:
        prose, _ = _scan_markdown(text, document)
    heading_source, _ = _scan_markdown(text, document, mask_inline_code=False)
    prose_lines = prose.splitlines()
    source_lines = heading_source.splitlines()
    headings: list[tuple[int, str]] = []
    for index, line in enumerate(prose_lines):
        match = _ATX_HEADING.match(line)
        if match:
            source = source_lines[index][match.start(2):] if match.group(2) else ""
            source = re.sub(r"[ \t]+#+[ \t]*$", "", source)
            headings.append((index + 1, source))
        elif (line.strip() and index + 1 < len(prose_lines)
              and _SETEXT_HEADING.match(prose_lines[index + 1])):
            headings.append((index + 1, source_lines[index].strip()))

    generated: set[str] = set()
    occurrences: dict[str, int] = {}
    for line, heading in headings:
        base = _slugify_heading(heading)
        occurrence = occurrences.get(base, 0)
        candidate = base if occurrence == 0 else f"{base}-{occurrence}"
        while candidate in generated:
            occurrence += 1
            candidate = f"{base}-{occurrence}"
        occurrences[base] = occurrence + 1
        generated.add(candidate)

    explicit: dict[str, int] = {}
    for match in _EXPLICIT_ANCHOR.finditer(prose):
        identifier = next(group for group in match.groups() if group is not None)
        identifier = _unescape_markdown(identifier)
        line = prose.count("\n", 0, match.start()) + 1
        if not identifier or any(character.isspace() for character in identifier):
            _fail(document, root, line, f"invalid explicit anchor: {identifier!r}")
        if identifier in explicit:
            _fail(document, root, line, f"duplicate explicit anchor: {identifier!r}")
        if identifier in generated:
            _fail(document, root, line, f"anchor collides with a heading: {identifier!r}")
        explicit[identifier] = line
    return generated | set(explicit)


def anchors(path: Path) -> set[str]:
    """Return valid heading and explicit HTML anchors in a Markdown file."""
    path = Path(path)
    text = _read_text(path)
    return _collect_anchors(text, path, None)


def _validate_target(target: str, document: Path, root: Path,
                     anchor_cache: dict[Path, set[str]]) -> Path | None:
    line = 0
    # The caller adds source location to errors; this helper resolves only.
    if target and (target.startswith(("/", "\\")) or _WINDOWS_DRIVE.match(target)):
        raise DocumentationError(f"absolute local path is not allowed: {target!r}")
    try:
        parsed = urlsplit(target)
    except ValueError as error:
        raise DocumentationError(f"malformed link target {target!r}: {error}") from error
    if parsed.scheme == "file":
        raise DocumentationError(f"file URLs are not allowed: {target!r}")
    if parsed.scheme or parsed.netloc:
        if not target.startswith(GITHUB_PREFIX):
            return None
        repository_path = target[len(GITHUB_PREFIX):]
        kind, separator, path = repository_path.partition("/main/")
        if not separator or kind not in ("blob", "tree"):
            return None
        destination = _resolve_local_path(
            unquote(path), root, root, document, line,
        )
    else:
        raw_path = unquote(parsed.path)
        destination = (document if not raw_path else
                       _resolve_local_path(raw_path, document.parent, root, document, line))
    try:
        exists = destination.exists()
    except OSError as error:
        raise DocumentationError(f"cannot inspect link target {target!r}: {error}") from error
    if not exists:
        raise DocumentationError(f"missing link target: {target!r}")
    if parsed.fragment and destination.suffix.lower() == ".md":
        fragment = unquote(parsed.fragment)
        if destination not in anchor_cache:
            text = _read_text(destination, root)
            anchor_cache[destination] = _collect_anchors(text, destination, root)
        if fragment not in anchor_cache[destination]:
            raise DocumentationError(f"missing anchor {fragment!r} in target: {target!r}")
    return destination


def validate_links(prose: str, document: Path, root: Path | None = None,
                   anchor_cache: dict[Path, set[str]] | None = None) -> int:
    """Validate all Markdown link targets and return the number of links."""
    root = root.resolve() if root is not None else None
    cache = {} if anchor_cache is None else anchor_cache
    count = 0
    for link in iter_markdown_links(prose, document, root):
        try:
            _validate_target(link.target, document, root, cache)
        except DocumentationError as error:
            _fail(document, root, link.line, str(error))
        count += 1
    return count


def _line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def validate_atlas(root: Path | str = ROOT) -> int:
    """Check that every Mermaid source has exactly one synchronized atlas block."""
    root = _repository_root(root)
    atlas = root / "docs/architecture/diagrams/README.md"
    text = _read_text(atlas, root)
    prose, fences = _scan_markdown(text, atlas)
    source_links = [
        link for link in iter_markdown_links(prose, atlas, root)
        if _unescape_markdown(link.label).strip() == "Editable Mermaid source"
    ]
    mermaid_blocks = [block for block in fences if block.info.strip().lower() == "mermaid"]
    files = sorted((root / "docs/architecture/diagrams").glob("*.mmd"))
    if not files:
        _fail(atlas, root, None, "Mermaid atlas has no .mmd source files")

    names: set[str] = set()
    for path in files:
        path = _contained_path(path, root)
        if not _DIAGRAM_NAME.fullmatch(path.name):
            _fail(path, root, None, "invalid Mermaid source filename")
        names.add(path.name)

    targets: set[str] = set()
    remaining = list(mermaid_blocks)
    for link in source_links:
        line = _line_number(text, link.start)
        if not _DIAGRAM_NAME.fullmatch(link.target):
            _fail(atlas, root, line, f"invalid Mermaid source link: {link.target!r}")
        if link.target in targets:
            _fail(atlas, root, line, f"duplicate Mermaid source link: {link.target}")
        targets.add(link.target)
        candidates = [
            block for block in remaining
            if block.start >= link.end and not text[link.end:block.start].strip()
        ]
        if len(candidates) != 1:
            _fail(atlas, root, line, "Mermaid source link must precede exactly one Mermaid block")
        block = candidates[0]
        remaining.remove(block)
        if not block.closed:
            _fail(atlas, root, _line_number(text, block.start), "unterminated Mermaid fence")
        source = root / "docs/architecture/diagrams" / link.target
        if not source.is_file():
            _fail(atlas, root, line, f"missing Mermaid source: {link.target}")
        body = text[block.content_start:block.content_end].strip()
        if body != _read_text(source, root).strip():
            _fail(atlas, root, line, f"Mermaid atlas is out of sync: {link.target}")

    if remaining:
        block = remaining[0]
        _fail(atlas, root, _line_number(text, block.start), "Mermaid block has no editable source link")
    if targets != names:
        missing = sorted(names - targets)
        extra = sorted(targets - names)
        details = []
        if missing:
            details.append(f"unreferenced files: {', '.join(missing)}")
        if extra:
            details.append(f"missing files: {', '.join(extra)}")
        _fail(atlas, root, None, "Mermaid atlas inventory mismatch (" + "; ".join(details) + ")")
    return len(files)


def validate(root: Path | str = ROOT) -> ValidationCounts:
    """Validate the repository documentation and return explicit PASS counts."""
    root = _repository_root(root)
    documents = discover_documents(root)
    anchor_cache: dict[Path, set[str]] = {}
    tables = 0
    links = 0
    for document in documents:
        text = _read_text(document, root)
        prose, _ = _scan_markdown(text, document)
        if document.suffix.lower() == ".md":
            anchor_cache[document] = _collect_anchors(text, document, root, prose)
        tables += validate_tables(prose, document, root)
        links += validate_links(prose, document, root, anchor_cache)
    diagrams = validate_atlas(root)
    return ValidationCounts(len(documents), tables, links, diagrams)



# Historical URLs in exact frozen/provenance records are intentional, not
# current navigation. No other tracked file should introduce the old location.
_HISTORICAL_REPOSITORY_REFERENCES = frozenset({
    "docs/realization/LOGICAL-BASELINE.md",
    "docs/detailed-design/companion-build-log-extract.json",
})
_OLD_REPOSITORY = re.compile(r"github\.com/" + "susmithmrm" + r"/ZARC(?:/|\b)", re.I)
_CONFLICT_MARKER = re.compile(r"^(?:<{7} |>{7} |\|{7} )")
_BACKUP_SUFFIXES = (".bak", ".orig", ".rej", ".swp", ".swo", ".pyc", ".pyo", "~")
_BACKUP_NAMES = {".ds_store", "thumbs.db", "__pycache__"}

def scan_repository_hygiene(root: Path | str, tracked: list[str]) -> dict:
    """Scan all tracked paths and UTF-8 lines; report duplicates without deleting them.

    Historical provenance and supported compatibility are not classified as waste.
    This is a structural maintenance check, not a dead-code or acceptance verdict.
    """
    root = _repository_root(root)
    groups: dict[str, list[str]] = {}
    seen: set[str] = set()
    text_files = line_count = historical_links = 0
    nontext: list[str] = []
    for relative in sorted(tracked):
        folded = relative.casefold()
        if folded in seen:
            _fail(root / relative, root, None, "duplicate case-insensitive tracked path")
        seen.add(folded)
        path = _contained_path(root / relative, root)
        if not path.is_file():
            _fail(path, root, None, "tracked file missing")
        if any(part.casefold() in _BACKUP_NAMES for part in Path(relative).parts) or folded.endswith(_BACKUP_SUFFIXES):
            _fail(path, root, None, "tracked backup or generated cache artifact")
        data = path.read_bytes()
        groups.setdefault(hashlib.sha256(data).hexdigest(), []).append(relative)
        try:
            if b"\x00" in data:
                nontext.append(relative)
                continue
            content = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            nontext.append(relative)
            continue
        text_files += 1
        for number, line in enumerate(content.splitlines(), 1):
            line_count += 1
            if _CONFLICT_MARKER.match(line):
                _fail(path, root, number, "unresolved merge conflict marker")
            if _OLD_REPOSITORY.search(line):
                if relative not in _HISTORICAL_REPOSITORY_REFERENCES:
                    _fail(path, root, number, "obsolete repository URL outside historical record")
                historical_links += 1
    return {
        "tracked_files": len(tracked),
        "text_files": text_files,
        "lines": line_count,
        "historical_links": historical_links,
        "nontext_files": nontext,
        "duplicate_groups": sorted(paths for paths in groups.values() if len(paths) > 1),
    }


def repository_hygiene(root: Path | str = ROOT) -> dict:
    root = _repository_root(root)
    try:
        raw = subprocess.check_output(
            ["git", "-C", str(root), "ls-files", "-z"], stderr=subprocess.PIPE,
        )
        tracked = [path for path in raw.decode("utf-8").split("\0") if path]
    except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
        raise DocumentationError(f"cannot enumerate tracked repository files: {error}") from error
    if not tracked:
        raise DocumentationError("tracked repository file inventory is empty")
    return scan_repository_hygiene(root, tracked)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="repository root to validate (default: this script's repository)")
    arguments = parser.parse_args(argv)
    try:
        counts = validate(arguments.root)
        hygiene = repository_hygiene(arguments.root) if arguments.root.resolve() == ROOT else None
    except DocumentationError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {counts.documents} documents, {counts.tables} tables, "
          f"{counts.links} links, {counts.diagrams} synchronized diagrams")
    if hygiene is not None:
        print(f"Repository hygiene: {hygiene['tracked_files']} tracked files, "
              f"{hygiene['text_files']} text files, {hygiene['lines']} lines, "
              f"{hygiene['historical_links']} retained historical URL references")
        for group in hygiene["duplicate_groups"]:
            print("Identical file group (review disposition): " + ", ".join(group))
        for path in hygiene["nontext_files"]:
            print("Non-text file (inventory only): " + path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
