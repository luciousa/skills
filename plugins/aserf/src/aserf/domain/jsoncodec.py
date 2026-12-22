"""Strict JSON and Phase 0 canonical digest contract (not RFC 8785)."""
from __future__ import annotations
import hashlib
import json
from typing import Any
from .errors import Invalid

MAX_JSON_BYTES = 4 * 1024 * 1024
MAX_DEPTH = 64

def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for k, v in pairs:
        if k in result:
            raise Invalid("Duplicate JSON object key.")
        result[k] = v
    return result

def _invalid_number(_: str) -> None:
    raise Invalid("Non-integer JSON number is not accepted by Phase 1.")

def _validate(value: Any, depth: int = 0) -> None:
    if depth > MAX_DEPTH:
        raise Invalid("JSON nesting exceeds the supported bound.", "INPUT_LIMIT")
    if isinstance(value, float):
        raise Invalid("Floats are not permitted in canonical records.")
    if isinstance(value, str):
        try: value.encode("utf-8", "strict")
        except UnicodeError as exc: raise Invalid("Invalid Unicode in JSON.") from exc
    elif isinstance(value, dict):
        for k, v in value.items():
            if not isinstance(k, str): raise Invalid("JSON object keys must be strings.")
            _validate(k, depth+1); _validate(v, depth+1)
    elif isinstance(value, list):
        for v in value: _validate(v, depth+1)
    elif value is not None and not isinstance(value, (bool, int)):
        raise Invalid("Unsupported canonical JSON value type.")

def loads(raw: bytes | str, *, max_bytes: int = MAX_JSON_BYTES) -> Any:
    try:
        data = raw.encode("utf-8", "strict") if isinstance(raw, str) else raw
        if len(data) > max_bytes:
            raise Invalid("JSON input exceeds the supported bound.", "INPUT_LIMIT")
        value = json.loads(data.decode("utf-8", "strict"), object_pairs_hook=_pairs,
                           parse_float=_invalid_number, parse_constant=_invalid_number)
        _validate(value)
        return value
    except Invalid: raise
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise Invalid("Malformed strict JSON input.") from exc

def canonical_bytes(value: Any) -> bytes:
    _validate(value)
    try:
        result = json.dumps(value, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise Invalid("Cannot encode canonical JSON.") from exc
    if len(result) > MAX_JSON_BYTES:
        raise Invalid("Canonical record exceeds the supported bound.", "INPUT_LIMIT")
    return result

def digest_bytes(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()

def digest(value: Any) -> str:
    return digest_bytes(canonical_bytes(value))

def subject_digest(value: dict[str, Any], own_field: str) -> str:
    return digest({k: v for k, v in value.items() if k != own_field})

def clone(value: Any) -> Any:
    return loads(canonical_bytes(value))
