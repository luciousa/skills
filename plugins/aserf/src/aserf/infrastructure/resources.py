"""Offline resource loading. Packaged assets are copied from root at build time."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from datetime import datetime
from uuid import UUID
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from jsonschema.exceptions import ValidationError, SchemaError
from ..domain.jsoncodec import loads, clone, digest
from ..domain.errors import Invalid, Unavailable, Integrity, Denied
from ..domain.models import ToolRequest, JsonRecord

def resource_root() -> Path:
    here = Path(__file__).resolve().parents[1]
    shipped = here / "_resources"
    if shipped.is_dir(): return shipped
    # Source checkout, never resolve against untrusted cwd.
    root = here.parents[1]
    if (root/"schemas/v1").is_dir() and (root/"contracts/v1").is_dir(): return root
    raise Unavailable("ASERF normative schema resources are missing.")

def _read(path: Path) -> Any:
    try: return loads(path.read_bytes())
    except OSError as exc: raise Integrity("Normative resource missing or inaccessible.") from exc

class ContractRegistry:
    """Local-only schema registry; no remote retrieval callback."""
    def __init__(self) -> None:
        root = resource_root()
        self._schemas = {p.stem: _read(p) for p in sorted((root/"schemas/v1").glob("*.json"))}
        if len(self._schemas)!=34: raise Integrity("Unexpected schema resource count.")
        registry = Registry()
        try:
            for schema in self._schemas.values():
                Draft202012Validator.check_schema(schema)
                registry = registry.with_resource(schema["$id"], Resource.from_contents(schema))
        except (SchemaError, ValueError, KeyError) as exc:
            raise Integrity("Normative schema registry invalid.") from exc
        self._registry = registry
        self._format = FormatChecker()
        # Ensure these checks work without optional jsonschema format extras.
        @self._format.checks("uuid", raises=(ValueError, AttributeError))
        def uuid_format(v: Any) -> bool:
            return not isinstance(v, str) or (str(UUID(v)) == v and len(v)==36)
        @self._format.checks("date-time", raises=(ValueError, TypeError))
        def time_format(v: Any) -> bool:
            if not isinstance(v,str): return True
            import re
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z",v): return False
            return datetime.fromisoformat(v[:-1]+"+00:00").utcoffset() is not None
        catalog = _read(root/"contracts/v1/tool-catalog.json")
        self._entries = {x["id"]: x for x in catalog["entries"]}
        if len(self._entries)!=52: raise Integrity("Unexpected tool catalog count.")
        self.profiles = frozenset(x["id"] for x in _read(root/"contracts/v1/profile-catalog.json")["entries"])
        self.adapters = frozenset(x["id"] for x in _read(root/"contracts/v1/adapter-catalog.json")["entries"])
        self._workflows = _read(root/"contracts/v1/workflows.json")
        self._skill_registry=None
    def _validate(self, shape: dict[str, Any], instance: Any) -> None:
        try: Draft202012Validator(shape,registry=self._registry,format_checker=self._format).validate(instance)
        except ValidationError as exc:
            # Never leak the value or arbitrary field name in errors.
            raise Invalid("Input does not satisfy the versioned contract.") from exc
        except Exception as exc:
            raise Integrity("Local schema validation could not resolve a normative contract.") from exc
    def validate(self, schema: str, instance: Any) -> None:
        if schema not in self._schemas: raise Invalid("Unknown schema.")
        self._validate(self._schemas[schema], instance)
    def validate_common(self, definition: str, instance: Any) -> None:
        self._validate({"$ref":f"https://aserf.local/schema/v1/common.json#/$defs/{definition}"},instance)
    def entry(self, tool_id: str) -> dict[str, Any]:
        if tool_id not in self._entries: raise Denied("Unknown catalog tool.", "COMMAND_UNKNOWN")
        return clone(self._entries[tool_id])
    def validate_request(self, payload: dict[str, Any]) -> ToolRequest:
        self.validate("tool-request",payload)
        e=self.entry(payload["tool_id"])
        self._validate(e["args_schema"],payload["args"])
        if e["project_required"] and payload["project_id"] is None: raise Invalid("Project identity required.")
        if e["task_required"] and payload["task_id"] is None: raise Invalid("Task identity required.")
        if e["expected_revision_required"] and payload["expected_task_revision"] is None: raise Invalid("Expected revision required.")
        return ToolRequest(JsonRecord.create(payload))
    def validate_result(self, result: dict[str, Any]) -> None:
        self.validate("tool-result",result)
        if result["status"]=="success":
            self._validate(self.entry(result["tool_id"])["success_data_schema"],result["data"])
    def catalog_digest(self) -> str:
        return digest(list(self._entries.values()))

    def workflows(self) -> dict[str, Any]:
        return clone(self._workflows)

    def skills(self):
        if self._skill_registry is None:
            from ..domain.skills import SkillRegistry
            self._skill_registry=SkillRegistry(self,resource_root())
        return self._skill_registry
