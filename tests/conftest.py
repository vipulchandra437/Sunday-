"""Make tests/ importable as a plain module directory for shared helpers."""

from __future__ import annotations

import sys
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))


from pytest import fixture as _pytest_fixture


@_pytest_fixture(autouse=True)
def _deterministic_resource_guard(monkeypatch):
    """Offline tests must not depend on the machine's live RAM.

    Dedicated resource tests construct ResourceGuard directly with their own
    readers, so they keep full coverage of the real thresholds.
    """
    import sunday.core.task_manager as task_manager

    real_guard = task_manager.ResourceGuard

    def healthy(*_args, **_kwargs):
        return real_guard(lambda: 8 * 1024**3)

    monkeypatch.setattr(task_manager, "ResourceGuard", healthy)
