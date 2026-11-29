"""Check that generic C translation units do not import target-private paths.

This static gate checks repository-visible source and compile-command edges. It
does not establish target selection, resolved vendor dependencies, or BSP
qualification.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import shlex

from evidence_io import dumps, loads, read_bytes, read_bytes_confined


PRIVATE_COMPONENTS = {"platform", "vendor", "bsp", "private"}
INCLUDE = re.compile(r"^\s*#\s*include\s*[<\"]([^>\"]+)[>\"]", re.MULTILINE)


def _tokens(entry: dict) -> list[str]:
    if "arguments" in entry and "command" in entry:
        raise ValueError("ambiguous compile command: supply arguments or command, not both")
    if "arguments" in entry:
        args = entry["arguments"]
        if not isinstance(args, list) or not all(isinstance(item, str) for item in args):
            raise ValueError("invalid compile arguments array")
        tokens = list(args)
    else:
        command = entry.get("command")
        if not isinstance(command, str) or not command.strip():
            return []
        # POSIX shlex removes backslashes from Windows paths. Refuse that
        # lossy interpretation instead of silently hiding private components.
        if "\\" in command:
            raise ValueError("ambiguous Windows command string; supply an arguments array")
        try:
            tokens = shlex.split(command, posix=True)
        except ValueError as exc:
            raise ValueError(f"ambiguous compile command string: {exc}") from None
    if not tokens:
        return []
    if any(not token for token in tokens):
        raise ValueError("compile command contains an empty argument")
    if any(token.startswith("@") for token in tokens):
        raise ValueError("compiler response files are not auditable")
    return tokens


def _under(path: Path, root: Path) -> Path | None:
    try:
        return path.resolve().relative_to(root.resolve())
    except ValueError:
        return None


def _private_path(value: str) -> bool:
    return bool(PRIVATE_COMPONENTS.intersection(Path(value.replace("\\", "/")).parts))


def dependency_errors(database: object, root: Path) -> tuple[list[str], dict]:
    errors: list[str] = []
    if not isinstance(database, list) or not database:
        return ["compile database must be a non-empty command array"], {}

    core_commands = 0
    for index, entry in enumerate(database):
        if not isinstance(entry, dict) or not isinstance(entry.get("file"), str):
            errors.append(f"compile command {index}: missing source file")
            continue
        directory = Path(entry.get("directory", root))
        source = Path(entry["file"])
        if not source.is_absolute():
            source = directory / source
        relative_source = _under(source, root)
        if relative_source is None or relative_source.parts[0] != "src" or source.suffix.lower() != ".c":
            continue
        core_commands += 1
        try:
            tokens = _tokens(entry)
        except ValueError as exc:
            errors.append(f"{relative_source.as_posix()}: {exc}")
            continue
        if not tokens:
            errors.append(f"{relative_source.as_posix()}: missing compile command")
            continue
        includes: list[str] = []
        i = 0
        while i < len(tokens):
            token = tokens[i]
            lowered=token.lower()
            if token == "-Xclang":
                if i + 1 >= len(tokens):
                    errors.append(f"{relative_source.as_posix()}: missing forwarded compiler argument")
                    i += 1
                    continue
                forwarded = tokens[i + 1]
                if forwarded in ("-include", "-imacros", "-I", "-isystem", "-iquote", "-idirafter"):
                    value_index = i + 2
                    if tokens[value_index] == "-Xclang":
                        value_index += 1
                    if value_index >= len(tokens):
                        errors.append(f"{relative_source.as_posix()}: missing forwarded include path")
                        i += 1
                        continue
                    includes.append(tokens[value_index])
                    i = value_index + 1
                    continue
                i += 2
                continue
            if token in ("-I", "-isystem", "-iquote", "-idirafter", "-include", "-imacros") or lowered in {"/i", "/fi", "/external:i"}:
                if i + 1 >= len(tokens):
                    errors.append(f"{relative_source.as_posix()}: missing include path after {token}")
                    i += 1
                    continue
                includes.append(tokens[i + 1])
                i += 2
                continue
            if token.startswith("-I") and len(token) > 2:
                includes.append(token[2:])
            elif lowered.startswith("/external:i") and len(token) > len("/external:I"):
                includes.append(token[len("/external:I"):])
            elif lowered.startswith("/i") and len(token) > 2:
                includes.append(token[2:])
            elif lowered.startswith("/fi") and len(token) > 3:
                includes.append(token[3:])
            elif token.startswith("-include=") or token.startswith("-imacros="):
                includes.append(token.split("=", 1)[1])
            elif token.startswith("-iquote") and len(token) > len("-iquote"):
                includes.append(token[len("-iquote"):])
            elif token.startswith("-isystem") and len(token) > len("-isystem"):
                includes.append(token[len("-isystem"):])
            elif token.startswith("-idirafter") and len(token) > len("-idirafter"):
                includes.append(token[len("-idirafter"):])
            i += 1
        for include in includes:
            resolved = Path(include)
            if not resolved.is_absolute():
                resolved = directory / resolved
            if _private_path(include) or (_under(resolved, root) is not None and
                                           _private_path(_under(resolved, root).as_posix())):
                errors.append(f"{relative_source.as_posix()}: private include path {include}")

    if core_commands == 0:
        errors.append("compile database contains no generic src/*.c commands")

    source_files = sorted((root / "src").rglob("*.c"))
    source_files += sorted((root / "include" / "zarc").rglob("*.h"))
    for path in source_files:
        relative = path.relative_to(root).as_posix()
        try:
            text = read_bytes_confined(root, path).decode("utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{relative}: cannot inspect includes: {exc}")
            continue
        # C translation phase 2 removes backslash-newline before directives
        # are recognized, including inside a directive name or its whitespace.
        text=re.sub(r"\\\r?\n","",text)
        for included in INCLUDE.findall(text):
            if _private_path(included):
                errors.append(f"{relative}: private header include {included}")

    return errors, {"generic_c_commands": core_commands,
                    "generic_sources_scanned": len(source_files),
                    "selected_targets": "NOT_ASSERTED"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compile-commands", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        database = loads(read_bytes(args.compile_commands).decode("utf-8"))
        errors, summary = dependency_errors(database, args.root)
    except (OSError, ValueError, TypeError) as exc:
        errors, summary = [f"cannot read compile database: {exc}"], {}
    summary.update(result="FAIL" if errors else "BOUNDARY_CHECKS_PASS",
                   errors=errors)
    print(dumps(summary, indent=2, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
