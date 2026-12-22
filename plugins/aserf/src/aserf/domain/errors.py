"""Stable, redaction-safe errors. Messages are controlled strings, not exception dumps."""
from __future__ import annotations
from dataclasses import dataclass

@dataclass
class AserfError(Exception):
    code: str
    message: str
    exit_code: int
    status: str

    def __str__(self) -> str:
        return self.message

class Invalid(AserfError):
    def __init__(self, message: str = "Invalid input or schema.", code: str = "INVALID_SCHEMA"):
        super().__init__(code, message, 2, "invalid")

class Denied(AserfError):
    def __init__(self, message: str = "Operation denied by Phase 1 boundaries.", code: str = "POLICY_PATH_DENIED"):
        super().__init__(code, message, 3, "blocked")

class ApprovalRequired(AserfError):
    def __init__(self, message: str = "Explicit local initialization consent required."):
        super().__init__("APPROVAL_MISSING", message, 4, "blocked")

class Conflict(AserfError):
    def __init__(self, message: str = "State or revision conflict; refresh and review.", code: str = "REVISION_CONFLICT"):
        super().__init__(code, message, 5, "conflict")

class Unavailable(AserfError):
    def __init__(self, message: str = "Capability is not available in Phase 1."):
        super().__init__("CAPABILITY_UNAVAILABLE", message, 6, "blocked")

class Integrity(AserfError):
    def __init__(self, message: str = "State integrity check failed. Do not modify or retry automatically."):
        super().__init__("INTEGRITY_FAILURE", message, 8, "failed")
