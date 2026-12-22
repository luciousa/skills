from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, Any

@dataclass(frozen=True, slots=True)
class CommitReceipt:
    transaction_id: str
    sequence: int
    commit_digest: str
    record_ref: str
    replayed: bool

@dataclass(frozen=True, slots=True)
class StateReport:
    consistent: bool
    transactions: int | None
    records: int | None
    pending_stages: int | None
    lock_present: bool | None
    missing_refs: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

class StatePort(Protocol):
    def check(self, max_records: int = 10000) -> StateReport: ...
    # Foundation-only storage primitive. Not a workflow or authorization interface.
    def commit_draft(self, draft: dict[str, Any], *, request_id: str,
                     expected_revision: int | None, correlation_id: str) -> CommitReceipt: ...
