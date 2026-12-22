"""Batch 2D: the visible task expires at its deadline even while a provider is blocked."""

from __future__ import annotations

import threading
import time
from collections.abc import Iterator

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.brain.providers.base import (
    CancelToken,
    ChatProvider,
    ChatRequest,
    ProviderState,
    ProviderStatus,
)
from sunday.core.config import Settings
from sunday.core.schemas import TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


class StubbornProvider(ChatProvider):
    """Ignores cancellation and stays blocked until the test releases it."""

    name = "stubborn"
    model = "stubborn"
    display_name = "Stubborn (TEST ONLY)"
    is_mock = True

    def __init__(self) -> None:
        self.release = threading.Event()
        self.entered = threading.Event()
        self.cancel_seen = False

    def list_local_models(self):
        return []

    def check_status(self):
        return ProviderStatus(state=ProviderState.READY, detail="stubborn")

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        self.entered.set()
        self.release.wait(timeout=30)
        self.cancel_seen = cancel.is_cancelled()
        yield '{"schema_version": 1, "kind": "chat", "message": "late", "steps": []}'

    def close(self) -> None:
        self.release.set()


@pytest.fixture
def stubborn():
    provider = StubbornProvider()
    yield provider
    provider.release.set()


def wait_for(predicate, timeout: float = 10.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return False


def test_task_expires_while_provider_is_blocked(stubborn) -> None:
    state = SimulationState()
    manager = AgentTaskManager(
        Settings(provider="mock"),
        stubborn,
        state=state,
        task_deadline_seconds=0.4,
    )
    events = []
    try:
        task = manager.submit("Read the note ideas and outline it.")
        assert stubborn.entered.wait(timeout=10)
        deadline = time.monotonic() + 10
        final = None
        while time.monotonic() < deadline:
            try:
                event = manager.events.get(timeout=0.1)
            except Exception:
                break
            events.append(event)
            if event.kind == "final":
                final = event
                break
        # The visible task expired while the provider worker is still blocked.
        assert final is not None
        assert final.state is TaskState.EXPIRED
        assert "took too long" in final.message
        assert not stubborn.release.is_set()
        assert task.state is TaskState.EXPIRED
        assert all(not step.result for step in task.steps)
        assert state.running_apps == {}
        # No second inference can start while the worker is still active.
        assert manager.is_busy is True
        with pytest.raises(Exception):
            manager.submit("Open Calculator.")
    finally:
        stubborn.release.set()
        assert wait_for(lambda: not manager.is_busy, timeout=15)
        manager.close()


def test_late_response_cannot_revive_and_next_request_works(stubborn) -> None:
    manager = AgentTaskManager(Settings(provider="mock"), stubborn, task_deadline_seconds=0.4)
    try:
        task = manager.submit("Read the note ideas and outline it.")
        assert stubborn.entered.wait(timeout=10)
        assert wait_for(lambda: task.state is TaskState.EXPIRED, timeout=10)
        stubborn.release.set()
        assert wait_for(lambda: not manager.is_busy, timeout=15)
        assert task.state is TaskState.EXPIRED  # not revived, not completed
        assert stubborn.cancel_seen is True  # cancellation was signalled
        provider2 = ScriptedProvider([])
        manager._provider = provider2
        manager._planner._provider = provider2
        next_task = manager.submit("Open Calculator.")
        final_event(run_task(manager))
        assert next_task.state is TaskState.COMPLETED
    finally:
        stubborn.release.set()
        manager.close()
