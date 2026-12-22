from __future__ import annotations
from pathlib import Path
from typing import Protocol

class PathPort(Protocol):
    root: Path
    fingerprint: str
    def target(self, relative: str, *, must_exist: bool = True, allow_root: bool = False) -> Path: ...
    def read(self, relative: str, *, max_bytes: int) -> bytes: ...
