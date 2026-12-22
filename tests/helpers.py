"""Shared test helpers. Not part of the shipped SUNDAY package."""

from __future__ import annotations

import queue
import time
from collections.abc import Callable, Iterator

from sunday.brain.providers.base import (
    CancelToken,
    ChatProvider,
    ChatRequest,
    LocalModel,
    ProviderState,
    ProviderStatus,
)
from sunday.core.errors import ProviderCancelled, ProviderError, ProviderTimeout
from sunday.core.schemas import AgentEvent, ApprovalOutcome, ApprovalRequest


class ScriptedProvider(ChatProvider):
    """Deterministic provider that returns queued replies (TEST ONLY)."""

    name = "scripted"
    model = "scripted"
    display_name = "Scripted (TEST ONLY)"
    is_mock = True

    def __init__(self, replies: list[str | Exception] | None = None) -> None:
        self.replies: list[str | Exception] = list(replies or [])
        self.requests: list[ChatRequest] = []
        self.closed = False

    def list_local_models(self) -> list[LocalModel]:
        return [LocalModel(id="scripted", digest="scripted", loaded=True)]

    def check_status(self) -> ProviderStatus:
        return ProviderStatus(state=ProviderState.READY, detail="Scripted provider (TEST ONLY).")

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        self.requests.append(request)
        if cancel.is_cancelled():
            raise ProviderCancelled("Generation cancelled.")
        if not self.replies:
            raise ProviderError("Scripted provider has no reply queued.")
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        yield reply

    def close(self) -> None:
        self.closed = True


class BlockingProvider(ChatProvider):
    """Streams nothing until cancelled; used to keep a task in flight (TEST ONLY)."""

    name = "blocking"
    model = "blocking"
    display_name = "Blocking (TEST ONLY)"
    is_mock = True

    def __init__(self, timeout: float = 10.0) -> None:
        self.timeout = timeout
        self.requests: list[ChatRequest] = []
        self.closed = False

    def list_local_models(self) -> list[LocalModel]:
        return [LocalModel(id="blocking", digest="blocking", loaded=True)]

    def check_status(self) -> ProviderStatus:
        return ProviderStatus(state=ProviderState.READY, detail="Blocking provider (TEST ONLY).")

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        self.requests.append(request)
        deadline = time.monotonic() + self.timeout
        while time.monotonic() < deadline:
            if cancel.wait(0.01):
                raise ProviderCancelled("Generation cancelled.")
        raise ProviderTimeout("Blocking provider timed out.")
        yield ""  # pragma: no cover - keeps this a generator

    def close(self) -> None:
        self.closed = True


def run_task(
    manager: object,
    *,
    approve: ApprovalOutcome | list[ApprovalOutcome] | None = ApprovalOutcome.APPROVED,
    timeout: float = 15.0,
) -> list[AgentEvent]:
    """Drain manager events until the final event, deciding approvals as asked."""
    events: list[AgentEvent] = []
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            event = manager.events.get(timeout=0.05)  # type: ignore[attr-defined]
        except queue.Empty:
            if not manager.is_busy:  # type: ignore[attr-defined]
                break
            continue
        events.append(event)
        if event.kind == "approval" and approve is not None:
            request = ApprovalRequest.model_validate(event.data)
            if isinstance(approve, list):
                outcome = approve.pop(0)
            else:
                outcome = approve
            manager.decide_approval(request.approval_id, outcome)  # type: ignore[attr-defined]
        if event.kind == "final":
            break
    return events


def final_event(events: list[AgentEvent]) -> AgentEvent:
    return next(event for event in events if event.kind == "final")


def wait_until(predicate: Callable[[], bool], timeout: float = 5.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.01)
    raise AssertionError("condition not met in time")
