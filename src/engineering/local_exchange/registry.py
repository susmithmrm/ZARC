"""Versioned schema registry with explicit incompatibility behaviour."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .serialization import load_json, sha256_file
from .json_schema import SchemaDefinitionError, validate


class SchemaError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@dataclass(frozen=True)
class ResolvedSchema:
    name: str
    schema_id: str
    version: str
    path: Path
    schema: dict
    sha256: str


class SchemaRegistry:
    def __init__(self, root: Path | None = None):
        self.root = Path(root) if root else Path(__file__).resolve().parents[3] / "interfaces" / "schemas" / "local-engineering"
        registry_path = self.root / "registry.json"
        if not registry_path.exists():
            raise SchemaError("SCHEMA_REGISTRY_MISSING", f"schema registry not found: {registry_path}")
        self.registry = load_json(registry_path)
        if self.registry.get("schema") != "zarc.schema-registry/1.0.0":
            raise SchemaError("SCHEMA_REGISTRY_INVALID", "unexpected schema registry format")
        self._cache: dict[str, ResolvedSchema] = {}

    def resolve(self, schema_id: str) -> ResolvedSchema:
        if schema_id in self._cache:
            return self._cache[schema_id]
        if not isinstance(schema_id, str) or "/" not in schema_id:
            raise SchemaError("SCHEMA_INCOMPATIBLE", f"invalid schema identifier: {schema_id!r}")
        name, version = schema_id.rsplit("/", 1)
        key = name[5:] if name.startswith("zarc.") else name
        entry = self.registry.get("schemas", {}).get(key)
        if not entry:
            raise SchemaError("SCHEMA_UNKNOWN", f"unknown schema: {schema_id}")
        try:
            major = int(version.split(".")[0])
        except ValueError as exc:
            raise SchemaError("SCHEMA_INCOMPATIBLE", f"invalid schema version: {schema_id}") from exc
        if major not in entry.get("supported_major", []):
            raise SchemaError(
                "SCHEMA_INCOMPATIBLE",
                f"{schema_id} has unsupported major version {major}; "
                f"supported major(s): {entry.get('supported_major')}",
            )
        if version != entry.get("current"):
            raise SchemaError(
                "SCHEMA_UNSUPPORTED",
                f"{schema_id} is not the supported version {name}/{entry.get('current')}",
            )
        path = self.root / entry["file"]
        schema = load_json(path)
        if schema.get("$id") != schema_id:
            raise SchemaError(
                "SCHEMA_ID_MISMATCH",
                f"{path.name} declares $id {schema.get('$id')!r}, expected {schema_id!r}",
            )
        try:
            validate({}, schema)
        except SchemaDefinitionError as exc:
            raise SchemaError("SCHEMA_DEFINITION_INVALID", f"{path.name}: {exc}") from exc
        resolved = ResolvedSchema(
            name=key,
            schema_id=schema_id,
            version=version,
            path=path,
            schema=schema,
            sha256=sha256_file(path),
        )
        self._cache[schema_id] = resolved
        return resolved

    def all_schemas(self) -> dict[str, ResolvedSchema]:
        for key, entry in self.registry.get("schemas", {}).items():
            self.resolve(f"zarc.{key}/{entry['current']}")
        return dict(self._cache)
