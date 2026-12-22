from __future__ import annotations
from typing import Protocol
from datetime import datetime, timezone

class Clock(Protocol):
    def now(self) -> str: ...

class SystemClock:
    def now(self) -> str:
        return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00","Z")
