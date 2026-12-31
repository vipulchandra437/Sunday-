"""Redacted, bounded, in-memory activity history. Never stores private content."""

from __future__ import annotations

import threading
import time
from collections import deque
from typing import Any

from sunday.core.schemas import ActivityRecord

MAX_ACTIVITY_RECORDS = 50
MAX_VALUE_LENGTH = 80

_SENSITIVE_KEYS = frozenset(
    {
        "content",
        "text",
        "query",
        "message",
        "title",
        "prompt",
        "response",
        "body",
        "password",
        "token",
        "key",
        "secret",
        "api_key",
        "authorization",
        "path",
        "filepath",
        "file_path",
        "url",
        "uri",
        "directory",
        "dir",
        "folder",
        "new_name",
        "destination",
    }
)


def redact_arguments(args: dict[str, Any]) -> dict[str, Any]:
    """Redact private text and target identifiers; keep only structural scalars."""
    redacted: dict[str, Any] = {}
    for name, value in args.items():
        lowered = name.lower()
        if lowered in _SENSITIVE_KEYS:
            redacted[name] = f"<redacted:{len(str(value))} chars>"
        elif isinstance(value, str) and len(value) > MAX_VALUE_LENGTH:
            redacted[name] = value[: MAX_VALUE_LENGTH - 3] + "..."
        elif isinstance(value, (str, int, float, bool)) or value is None:
            redacted[name] = value
        elif isinstance(value, dict):
            redacted[name] = "<structured>"
        else:
            redacted[name] = f"<{type(value).__name__}>"
    return redacted


class ActivityLog:
    """Bounded in-memory audit trail of agent activity (no conversation content)."""

    def __init__(self, max_records: int = MAX_ACTIVITY_RECORDS) -> None:
        self._records: deque[ActivityRecord] = deque(maxlen=max_records)
        self._lock = threading.Lock()

    def record(
        self,
        *,
        task_id: str,
        capability: str,
        permission: str = "",
        verification: str = "",
        status: str = "",
    ) -> ActivityRecord:
        record = ActivityRecord(
            timestamp=round(time.time(), 3),
            task_id=task_id,
            capability=capability[:200],
            permission=permission[:100],
            simulation=True,
            verification=verification[:100],
            status=status[:100],
        )
        with self._lock:
            self._records.append(record)
        return record

    def snapshot(self) -> list[ActivityRecord]:
        with self._lock:
            return list(self._records)

    def clear(self) -> None:
        with self._lock:
            self._records.clear()
