"""Typed enums and immutable identity/transport value objects."""
from __future__ import annotations
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Mapping
from .jsoncodec import canonical_bytes, loads

class Mode(StrEnum):
    DISCOVER="DISCOVER"; PLAN_ONLY="PLAN_ONLY"; IMPLEMENT="IMPLEMENT"
    VERIFY_ONLY="VERIFY_ONLY"; REVIEW_ONLY="REVIEW_ONLY"; HANDOFF="HANDOFF"
class State(StrEnum):
    CREATED="CREATED"; DISCOVERY="DISCOVERY"; PLANNING="PLANNING"
    AWAITING_APPROVAL="AWAITING_APPROVAL"; APPROVED="APPROVED"; IMPLEMENTING="IMPLEMENTING"
    VERIFYING="VERIFYING"; REVIEWING="REVIEWING"; READY_TO_COMPLETE="READY_TO_COMPLETE"
    COMPLETED="COMPLETED"; PAUSED="PAUSED"; CANCELLED="CANCELLED"
class Risk(StrEnum):
    R0="R0"; R1="R1"; R2="R2"; R3="R3"; R4="R4"
class Status(StrEnum):
    SUCCESS="success"; BLOCKED="blocked"; INVALID="invalid"; FAILED="failed"
    TIMEOUT="timeout"; INTERRUPTED="interrupted"; CONFLICT="conflict"; UNKNOWN="unknown"

@dataclass(frozen=True, slots=True)
class JsonRecord:
    """Immutable serialized representation; never expose mutable canonical state."""
    canonical: bytes
    @classmethod
    def create(cls, value: Mapping[str, Any]) -> JsonRecord:
        return cls(canonical_bytes(dict(value)))
    def as_dict(self) -> dict[str, Any]:
        return loads(self.canonical)

@dataclass(frozen=True, slots=True)
class ToolRequest:
    record: JsonRecord
    @property
    def tool_id(self) -> str: return self.record.as_dict()["tool_id"]
    @property
    def args(self) -> dict[str, Any]: return self.record.as_dict()["args"]

@dataclass(frozen=True, slots=True)
class ToolResult:
    record: JsonRecord
    exit_code: int
    def as_dict(self) -> dict[str, Any]: return self.record.as_dict()
