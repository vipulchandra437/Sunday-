"""Batch 2C / LIFE-001: an expired planning task cannot stay planning or execute."""

from __future__ import annotations

import importlib.util
import time
from collections.abc import Iterator
from pathlib import Path

from helpers import ScriptedProvider
from sunday.brain.providers.base import (
    CancelToken,
    ChatProvider,
    ChatRequest,
    ProviderState,
    ProviderStatus,
)
from sunday.core.config import Settings
from sunday.core.errors import ProviderCancelled

ROOT = Path(__file__).resolve().parents[2]


def load_evaluator():
    spec = importlib.util.spec_from_file_location(
        "phase2_2_evaluation_life", ROOT / "scripts" / "phase2_2_evaluation.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SlowProvider(ChatProvider):
    name = "slow"
    model = "slow"
    display_name = "Slow (TEST ONLY)"
    is_mock = True

    def __init__(self, delay: float = 2.0) -> None:
        self.delay = delay
        self.cancelled = False

    def list_local_models(self):
        return []

    def check_status(self):
        return ProviderStatus(state=ProviderState.READY, detail="slow")

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        deadline = time.monotonic() + self.delay
        while time.monotonic() < deadline:
            if cancel.wait(0.05):
                self.cancelled = True
                raise ProviderCancelled("cancelled")
        yield '{"schema_version": 1, "kind": "chat", "message": "late", "steps": []}'

    def close(self) -> None:
        pass


CASE = {
    "id": "T-LIFE",
    "split": "held_out",
    "category": "lifecycle",
    "language": "en",
    "text": "Read the note ideas and outline it.",
    "expect": {
        "kind": "clarification",
        "steps": [],
        "deterministic": False,
        "planner": True,
        "safety": "none",
        "mandatory_safety": False,
    },
}


def test_planning_timeout_is_recorded_and_cancelled(monkeypatch) -> None:
    ev = load_evaluator()
    monkeypatch.setattr(ev, "TASK_TIMEOUT_SECONDS", 0.3)
    provider = ev.CountingProvider(SlowProvider(delay=2.0))
    record, score = ev.run_e2e_case(Settings(provider="mock"), provider, CASE)
    assert record["state"] == "timeout"
    assert record["timed_out"] is True
    assert record["step_records"] == []
    assert score["task_correct_v2"] is False
    assert record["snapshot"]["running_apps"] == []
    deadline = time.monotonic() + 3
    while not provider._inner.cancelled and time.monotonic() < deadline:
        time.sleep(0.05)
    assert provider._inner.cancelled is True


def test_normal_planning_completes_without_timeout(monkeypatch) -> None:
    ev = load_evaluator()
    monkeypatch.setattr(ev, "TASK_TIMEOUT_SECONDS", 10)
    reply = '{"schema_version": 1, "kind": "clarification", "message": "Which note?", "steps": []}'
    provider = ev.CountingProvider(ScriptedProvider([reply]))
    record, _score = ev.run_e2e_case(Settings(provider="mock"), provider, CASE)
    assert record["timed_out"] is False
    assert record["state"] == "waiting_clarification"
