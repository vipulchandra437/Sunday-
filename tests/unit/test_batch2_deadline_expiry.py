"""Batch 2D: the visible task expires at its deadline even while a provider is blocked."""

from __future__ import annotations

import queue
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


def wait_for(predicate, timeout: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return False


def next_event(manager, predicate, timeout: float = 10.0):
    """Read events until predicate matches; queue.Empty is not a stop condition."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            event = manager.events.get(timeout=max(0.05, deadline - time.monotonic()))
        except queue.Empty:
            continue
        if predicate(event):
            return event
    return None


def test_task_expires_while_provider_is_blocked(stubborn) -> None:
    state = SimulationState()
    manager = AgentTaskManager(
        Settings(provider="mock"), stubborn, state=state, task_deadline_seconds=0.4
    )
    try:
        task = manager.submit("Read the note ideas and outline it.")
        assert stubborn.entered.wait(timeout=10)
        final = next_event(manager, lambda event: event.kind == "final")
        # The visible task expired while the provider worker is still blocked.
        assert final is not None
        assert final.state is TaskState.EXPIRED
        assert "took too long" in final.message
        assert not stubborn.release.is_set()
        assert task.state is TaskState.EXPIRED
        assert all(not step.result for step in task.steps)
        assert state.running_apps == {}
        # No second inference can start while the worker is still active: a new task is queued.
        assert manager.is_busy is True
        queued = manager.submit("Open Calculator.")
        assert queued.state is TaskState.IDLE
    finally:
        stubborn.release.set()
        assert wait_for(lambda: not manager.is_busy)
        manager.close()


def test_late_response_cannot_revive_and_next_request_works(stubborn) -> None:
    manager = AgentTaskManager(Settings(provider="mock"), stubborn, task_deadline_seconds=0.4)
    try:
        task = manager.submit("Read the note ideas and outline it.")
        assert stubborn.entered.wait(timeout=10)
        assert wait_for(lambda: task.state is TaskState.EXPIRED)
        stubborn.release.set()
        assert wait_for(lambda: not manager.is_busy)
        assert wait_for(lambda: manager._worker is None)
        assert task.state is TaskState.EXPIRED  # not revived, not completed
        assert stubborn.cancel_seen is True  # cancellation was signalled
        next_task = manager.submit("Open Calculator.")
        final_event(run_task(manager))
        assert wait_for(lambda: next_task.state is TaskState.COMPLETED)
    finally:
        stubborn.release.set()
        manager.close()


def test_delayed_executor_cannot_mutate_after_expiry() -> None:
    """The mutation boundary re-checks the deadline after a blocked dispatch."""
    state = SimulationState()
    manager = AgentTaskManager(
        Settings(provider="mock"), ScriptedProvider([]), state=state, task_deadline_seconds=0.4
    )
    entered = threading.Event()
    release = threading.Event()
    real_execute = manager._executor.execute

    def blocking(*args, **kwargs):
        entered.set()
        release.wait(timeout=10)
        return real_execute(*args, **kwargs)

    manager._executor.execute = blocking  # type: ignore[method-assign]
    try:
        task = manager.submit("Open Calculator.")
        assert entered.wait(timeout=10)
        assert wait_for(lambda: task.state is TaskState.EXPIRED)
        release.set()
        assert wait_for(lambda: not manager.is_busy)
        assert "calculator" not in state.running_apps
        assert task.state is TaskState.EXPIRED
    finally:
        release.set()
        manager.close()
