"""M8: agent orchestration, state machine, approvals, partial failure, cancellation."""

from __future__ import annotations

import dataclasses
import json
import time

import pytest

from helpers import BlockingProvider, ScriptedProvider, final_event, run_task, wait_until
from sunday.core.approval import ApprovalManager
from sunday.core.config import Settings
from sunday.core.errors import InvalidTransitionError, ProviderError, TaskBusyError
from sunday.core.registry import ToolRegistry, build_default_registry
from sunday.core.schemas import (
    ApprovalOutcome,
    PermissionLevel,
    StepStatus,
    TaskRecord,
    TaskState,
)
from sunday.core.task_manager import AgentTaskManager, apply_transition
from sunday.tools.base import SimulationState


@pytest.fixture
def managers():
    created: list[AgentTaskManager] = []

    def factory(provider=None, **kwargs) -> AgentTaskManager:
        manager = AgentTaskManager(
            Settings(provider="mock"), provider or ScriptedProvider([]), **kwargs
        )
        created.append(manager)
        return manager

    yield factory
    for manager in created:
        manager.close()


def reply(**fields: object) -> str:
    return json.dumps({"schema_version": 1, **fields}, ensure_ascii=False)


def action(*steps: dict) -> str:
    return reply(kind="action", steps=list(steps))


def proposed(tool: str, args: dict, depends_on: list[int] | None = None) -> dict:
    step: dict = {"tool": tool, "args": args}
    if depends_on:
        step["depends_on"] = depends_on
    return step


def test_fast_path_uses_zero_ai_calls(managers) -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = managers(provider, state=state)
    manager.submit("Open Calculator")
    events = run_task(manager)
    assert final_event(events).state is TaskState.COMPLETED
    assert provider.requests == []
    assert "calculator" in state.running_apps


def test_multi_action_fast_path(managers) -> None:
    manager = managers(ScriptedProvider([]))
    manager.submit("Open Calculator and check RAM")
    events = run_task(manager)
    assert final_event(events).state is TaskState.COMPLETED
    verified = [
        event for event in events if event.kind == "step" and event.data.get("status") == "verified"
    ]
    assert len(verified) == 2


def test_invalid_argument_fails_without_planning(managers) -> None:
    provider = ScriptedProvider([])
    manager = managers(provider)
    manager.submit("Set volume to 150.")
    events = run_task(manager)
    final = final_event(events)
    assert final.state is TaskState.FAILED
    assert "between 0 and 100" in final.message
    assert provider.requests == []


def test_unrequested_destructive_action_is_blocked(managers) -> None:
    state = SimulationState()
    provider = ScriptedProvider([action(proposed("file.trash", {"path": "docs/readme.txt"}))])
    manager = managers(provider, state=state)
    manager.submit("Read my file")
    events = run_task(manager)
    assert final_event(events).state is TaskState.BLOCKED
    assert "docs/readme.txt" in state.files
    assert state.trashed == {}


def test_chat_intent_uses_plain_generation_without_tools(managers) -> None:
    provider = ScriptedProvider(["Hello! How can I help?"])
    manager = managers(provider)
    manager.submit("Hello Sunday")
    events = run_task(manager)
    assert final_event(events).state is TaskState.COMPLETED
    assert "Hello!" in final_event(events).message
    assert len(provider.requests) == 1
    assert provider.requests[0].response_schema is None  # no tool/plan schema for chat


def test_ambiguous_request_is_clarified_without_model_call(managers) -> None:
    provider = ScriptedProvider([])
    manager = managers(provider)
    manager.submit("Open it")
    events = run_task(manager)
    assert final_event(events).state is TaskState.WAITING_CLARIFICATION
    assert "Which app" in final_event(events).message
    assert provider.requests == []


def test_unsupported_capability_requests_clarification(managers) -> None:
    provider = ScriptedProvider([reply(kind="unsupported", message="No tool for that.")])
    manager = managers(provider)
    manager.submit("Launch a rocket")
    events = run_task(manager)
    assert final_event(events).state is TaskState.WAITING_CLARIFICATION
    assert "No tool" in final_event(events).message


def test_approved_consequential_action_simulated(managers) -> None:
    state = SimulationState()
    provider = ScriptedProvider([action(proposed("file.trash", {"path": "docs/readme.txt"}))])
    manager = managers(provider, state=state)
    manager.submit("Delete the file docs/readme.txt")
    events = run_task(manager, approve=ApprovalOutcome.APPROVED)
    assert any(event.kind == "approval" for event in events)
    assert final_event(events).state is TaskState.COMPLETED
    assert "docs/readme.txt" in state.trashed


def test_denied_action_simulates_nothing(managers) -> None:
    state = SimulationState()
    provider = ScriptedProvider([action(proposed("file.trash", {"path": "docs/readme.txt"}))])
    manager = managers(provider, state=state)
    manager.submit("Delete the file docs/readme.txt")
    events = run_task(manager, approve=ApprovalOutcome.DENIED)
    assert final_event(events).state is TaskState.BLOCKED
    assert "docs/readme.txt" in state.files
    assert state.trashed == {}


def test_expired_approval_stops_task(managers) -> None:
    approvals = ApprovalManager(ttl_seconds=0.15)
    provider = ScriptedProvider([action(proposed("file.trash", {"path": "docs/readme.txt"}))])
    manager = managers(provider, approvals=approvals)
    manager.submit("Delete the file docs/readme.txt")
    events = run_task(manager, approve=None, timeout=10)
    assert final_event(events).state is TaskState.EXPIRED


def test_cancel_during_approval(managers) -> None:
    provider = ScriptedProvider([action(proposed("file.trash", {"path": "docs/readme.txt"}))])
    manager = managers(provider)
    manager.submit("Delete the file docs/readme.txt")
    final = None
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        event = manager.events.get(timeout=1.0)
        if event.kind == "approval":
            assert manager.cancel() is True
        if event.kind == "final":
            final = event
            break
    assert final is not None
    assert final.state is TaskState.CANCELLED


def _registry_with_failing_read(attempts: dict) -> ToolRegistry:
    """Test-only registry: file.read keeps its schema but raises at execution."""
    from dataclasses import replace

    from sunday.core.schemas import ToolCategory

    base = build_default_registry()

    def boom(state, args):
        attempts["read"] += 1
        raise ValueError("Injected runtime failure")

    specs = [
        replace(spec, execute=boom) if spec.tool_id == "file.read" else spec
        for spec in base.catalog(list(ToolCategory))
    ]
    return ToolRegistry(specs)


def test_partial_failure_skips_dependents(managers) -> None:
    # A runtime-only failure (injected at execution) still yields PARTIAL.
    attempts = {"read": 0}
    plan = action(
        proposed("file.create", {"path": "audit.txt", "content": "x"}),
        proposed("file.read", {"path": "docs/readme.txt"}),
        proposed("file.list", {}, depends_on=[2]),
    )
    manager = managers(ScriptedProvider([plan]), registry=_registry_with_failing_read(attempts))
    task = manager.submit("Create a file audit.txt and read docs/readme.txt then list files")
    events = run_task(manager)
    assert final_event(events).state is TaskState.PARTIAL
    statuses = [step.status for step in task.steps]
    assert statuses == [StepStatus.VERIFIED, StepStatus.FAILED, StepStatus.SKIPPED]
    assert attempts["read"] == 1


def test_invalid_state_transition_rejected() -> None:
    task = TaskRecord(
        task_id="task_1", generation=1, request_text="x", created_at=0.0, deadline_at=1.0
    )
    with pytest.raises(InvalidTransitionError):
        apply_transition(task, TaskState.COMPLETED)
    apply_transition(task, TaskState.INTERPRETING)
    assert task.state is TaskState.INTERPRETING


def test_expired_task_rejected(managers) -> None:
    manager = managers(ScriptedProvider([]), task_deadline_seconds=-1.0)
    manager.submit("Open Calculator")
    events = run_task(manager)
    assert final_event(events).state is TaskState.EXPIRED


def test_single_active_task_and_bounded_queue(managers) -> None:
    manager = managers(BlockingProvider(), max_pending=1)
    manager.submit("Lock my computer")
    wait_until(lambda: manager.active_task is not None)
    manager.submit("Lock my computer")
    with pytest.raises(TaskBusyError):
        manager.submit("Lock my computer")
    assert manager.is_busy
    manager.cancel()


def test_fast_path_cannot_bypass_policy(managers) -> None:
    registry = build_default_registry()
    specs = [
        dataclasses.replace(spec, risk=PermissionLevel.CONFIRM)
        if spec.tool_id == "app.open"
        else spec
        for spec in registry.specs()
    ]
    manager = managers(ScriptedProvider([]), registry=ToolRegistry(specs))
    manager.submit("Open Calculator")
    events = run_task(manager)
    assert any(event.kind == "approval" for event in events)
    assert final_event(events).state is TaskState.COMPLETED


def test_one_approval_cannot_authorize_another_action(managers) -> None:
    state = SimulationState()
    plan = action(
        proposed("file.trash", {"path": "docs/readme.txt"}),
        proposed("file.trash", {"path": "data/report.csv"}),
    )
    manager = managers(ScriptedProvider([plan]), state=state)
    manager.submit("Delete both files")
    events = run_task(manager, approve=[ApprovalOutcome.APPROVED, ApprovalOutcome.DENIED])
    assert final_event(events).state is TaskState.BLOCKED
    assert "docs/readme.txt" in state.files
    assert "data/report.csv" in state.files
    assert state.trashed == {}


def test_provider_failure_never_falls_back(managers) -> None:
    provider = ScriptedProvider([ProviderError("boom")])
    manager = managers(provider)
    manager.submit("Lock my computer")
    events = run_task(manager)
    final = final_event(events)
    assert final.state is TaskState.FAILED
    assert len(provider.requests) == 1


def test_planner_context_is_bounded(managers) -> None:
    from sunday.brain.providers.base import ChatMessage

    provider = ScriptedProvider([reply(kind="chat", message="ok")])
    manager = managers(provider)
    history = [ChatMessage(role="user", content=f"h{index}" * 400) for index in range(10)]
    manager.submit("Lock my computer", history=history)
    run_task(manager)
    request = provider.requests[0]
    prompt = "\n".join(message.content for message in request.messages)
    assert "h9" in prompt
    assert "h0" not in prompt  # only the last 4 history messages
    assert request.num_ctx == 4096
    assert request.max_tokens <= 700


def test_close_is_quick_while_blocked() -> None:
    manager = AgentTaskManager(Settings(provider="mock"), BlockingProvider())
    manager.submit("Lock my computer")
    wait_until(lambda: manager.active_task is not None)
    started = time.monotonic()
    manager.close()
    assert time.monotonic() - started < 5
