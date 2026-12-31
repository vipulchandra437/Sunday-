"""Batch 7D: event-controlled concurrency and in-flight outcome truthfulness."""

from __future__ import annotations

import json
import queue
import threading
from dataclasses import replace

from helpers import ScriptedProvider, final_event, run_task, wait_until
from sunday.core.config import Settings
from sunday.core.executor import SimulatedExecutor
from sunday.core.registry import ToolRegistry, build_default_registry
from sunday.core.schemas import ActionStep, StepStatus, TaskState, ToolStatus
from sunday.core.task_manager import (
    IN_FLIGHT_CANCEL_MESSAGE,
    IN_FLIGHT_TIMEOUT_MESSAGE,
    AgentTaskManager,
)
from sunday.tools.base import SimulationState


def action(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


def slow_registry(
    tool_id: str,
    entered: threading.Event,
    release: threading.Event,
    calls: list[str],
) -> ToolRegistry:
    """Replace one simulated tool with an event-controlled blocking wrapper."""
    specs = []
    for spec in build_default_registry().specs():
        if spec.tool_id == tool_id:
            original = spec.execute

            def slow(state, args, _original=original, _calls=calls, _tool=tool_id):
                _calls.append(_tool)
                entered.set()
                release.wait(timeout=10)
                return _original(state, args)

            spec = replace(spec, execute=slow)
        specs.append(spec)
    return ToolRegistry(specs)


def recovering_registry(tool_id: str, calls: list[str]) -> ToolRegistry:
    """Count real simulated tool execution without blocking."""
    specs = []
    for spec in build_default_registry().specs():
        if spec.tool_id == tool_id:
            original = spec.execute

            def counted(state, args, _original=original, _calls=calls, _tool=tool_id):
                _calls.append(_tool)
                return _original(state, args)

            spec = replace(spec, execute=counted)
        specs.append(spec)
    return ToolRegistry(specs)


def test_cancel_during_in_flight_reports_unknown_outcome_without_rollback_claim() -> None:
    entered = threading.Event()
    release = threading.Event()
    spec_calls: list[str] = []
    state = SimulationState()
    registry = slow_registry("system.volume", entered, release, spec_calls)
    provider = ScriptedProvider([action({"tool": "system.volume", "args": {"value": 25}})])
    manager = AgentTaskManager(Settings(provider="mock"), provider, registry=registry, state=state)
    executor_calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        executor_calls.append(step.tool)
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    try:
        task = manager.submit("Set volume to 25.")
        assert entered.wait(timeout=10)
        assert manager._executor.in_flight is True
        manager.cancel()
        release.set()
        events = run_task(manager)
        final = final_event(events)
        assert final.state is TaskState.UNKNOWN_OUTCOME
        assert final.message == IN_FLIGHT_CANCEL_MESSAGE
        assert "Nothing was executed" not in final.message
        assert "no rollback is claimed" in final.message
        assert task.state is TaskState.UNKNOWN_OUTCOME
        assert task.steps[0].status is StepStatus.FAILED
        assert task.steps[0].result is not None
        assert task.steps[0].result.status is ToolStatus.UNKNOWN_OUTCOME
        assert executor_calls == ["system.volume"]
        assert spec_calls == ["system.volume"]  # no automatic retry
        assert state.volume == 25  # in-flight simulation may have happened; no rollback
        assert manager._executor.in_flight is False
    finally:
        release.set()
        manager.close()


def test_deadline_during_in_flight_reports_unknown_outcome_and_late_result_cannot_revive() -> None:
    entered = threading.Event()
    release = threading.Event()
    spec_calls: list[str] = []
    state = SimulationState()
    registry = slow_registry("system.volume", entered, release, spec_calls)
    provider = ScriptedProvider([action({"tool": "system.volume", "args": {"value": 25}})])
    manager = AgentTaskManager(
        Settings(provider="mock"),
        provider,
        registry=registry,
        state=state,
        task_deadline_seconds=0.35,
    )
    executor_calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        executor_calls.append(step.tool)
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    try:
        task = manager.submit("Set volume to 25.")
        assert entered.wait(timeout=10)
        assert manager._executor.in_flight is True
        wait_until(lambda: task.state is TaskState.UNKNOWN_OUTCOME)
        events = run_task(manager)
        final = final_event(events)
        assert final.state is TaskState.UNKNOWN_OUTCOME
        assert final.message == IN_FLIGHT_TIMEOUT_MESSAGE
        assert "Nothing was executed" not in final.message
        release.set()
        wait_until(lambda: not manager.is_busy)
        wait_until(lambda: manager._worker is None)
        assert task.state is TaskState.UNKNOWN_OUTCOME
        assert task.steps[0].status is StepStatus.FAILED
        assert task.steps[0].result is not None
        assert task.steps[0].result.status is ToolStatus.UNKNOWN_OUTCOME
        assert executor_calls == ["system.volume"]
        assert spec_calls == ["system.volume"]  # no automatic retry
        assert state.volume == 25  # the late in-flight result cannot be undone or revived
        leftover = []
        while True:
            try:
                leftover.append(manager.events.get_nowait())
            except queue.Empty:
                break
        assert [event for event in leftover if event.kind == "final"] == []
        assert manager._executor.in_flight is False
    finally:
        release.set()
        manager.close()


def test_cancel_before_dispatch_never_runs_the_simulated_operation() -> None:
    spec_calls: list[str] = []
    state = SimulationState()
    registry = recovering_registry("app.open", spec_calls)
    manager = AgentTaskManager(
        Settings(provider="mock"),
        ScriptedProvider([]),
        registry=registry,
        state=state,
    )
    entered = threading.Event()
    release = threading.Event()
    executor_calls: list[str] = []
    real_execute = manager._executor.execute

    def blocking(step, task_id, resolved_args=None, cancel=None):
        executor_calls.append(step.tool)
        entered.set()
        release.wait(timeout=10)
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = blocking  # type: ignore[method-assign]
    try:
        task = manager.submit("Open Calculator.")
        assert entered.wait(timeout=10)
        manager.cancel()
        release.set()
        events = run_task(manager)
        final = final_event(events)
        assert final.state is TaskState.CANCELLED
        assert task.state is TaskState.CANCELLED
        assert "calculator" not in state.running_apps
        assert spec_calls == []
        assert executor_calls == ["app.open"]
        assert task.steps[0].result is not None
        assert task.steps[0].result.status is ToolStatus.CANCELLED
        assert task.steps[0].status is StepStatus.CANCELLED
    finally:
        release.set()
        manager.close()


def test_cancel_after_first_verified_step_prevents_dispatching_second_step() -> None:
    state = SimulationState()
    plan = action(
        {"tool": "system.volume", "args": {"value": 25}},
        {"tool": "system.brightness", "args": {"value": 40}},
    )
    manager = AgentTaskManager(Settings(provider="mock"), ScriptedProvider([plan]), state=state)
    calls: list[str] = []
    after_first = threading.Event()
    release = threading.Event()
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append(step.tool)
        result = real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)
        if len(calls) == 1:
            after_first.set()
            release.wait(timeout=10)
        return result

    manager._executor.execute = spy  # type: ignore[method-assign]
    try:
        task = manager.submit("Set volume to 25 and brightness to 40.")
        assert after_first.wait(timeout=10)
        manager.cancel()
        release.set()
        events = run_task(manager)
        final = final_event(events)
        assert final.state is TaskState.CANCELLED
        assert "Verified simulated steps are kept" in final.message
        assert calls == ["system.volume"]
        assert state.volume == 25
        assert state.brightness == 70
        assert task.steps[0].status is StepStatus.VERIFIED
        assert task.steps[1].status is StepStatus.CANCELLED
        assert task.steps[1].result is None
    finally:
        release.set()
        manager.close()


def test_deadline_after_first_verified_step_prevents_dispatching_second_step() -> None:
    clock = [0.0]
    state = SimulationState()
    plan = action(
        {"tool": "system.volume", "args": {"value": 25}},
        {"tool": "system.brightness", "args": {"value": 40}},
    )
    manager = AgentTaskManager(
        Settings(provider="mock"),
        ScriptedProvider([plan]),
        state=state,
        clock=lambda: clock[0],
        task_deadline_seconds=10.0,
    )
    calls: list[str] = []
    after_first = threading.Event()
    release = threading.Event()
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append(step.tool)
        result = real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)
        if len(calls) == 1:
            after_first.set()
            release.wait(timeout=10)
        return result

    manager._executor.execute = spy  # type: ignore[method-assign]
    try:
        task = manager.submit("Set volume to 25 and brightness to 40.")
        assert after_first.wait(timeout=10)
        clock[0] = 11.0
        release.set()
        events = run_task(manager)
        final = final_event(events)
        assert final.state is TaskState.EXPIRED
        assert "Stopped before step 2" in final.message
        assert "1 completed step(s) are recorded" in final.message
        assert calls == ["system.volume"]
        assert state.volume == 25
        assert state.brightness == 70
        assert task.steps[0].status is StepStatus.VERIFIED
        assert task.steps[1].status is StepStatus.CANCELLED
        assert task.steps[1].result is None
    finally:
        release.set()
        manager.close()


def test_executor_pre_cancel_is_cancelled_and_in_flight_cancel_is_unknown() -> None:
    state = SimulationState()
    step = ActionStep(action_id="act_1", tool="system.volume", args={"value": 25})
    executor = SimulatedExecutor(build_default_registry(), state)
    pre = executor.execute(step, "task_1", cancel=lambda: True)
    assert pre.status is ToolStatus.CANCELLED
    assert state.volume == 50

    cancel_flag = [False]
    specs = []
    for spec in build_default_registry().specs():
        if spec.tool_id == "system.volume":
            original = spec.execute

            def in_flight_cancel(state, args, _original=original):
                cancel_flag[0] = True
                return _original(state, args)

            spec = replace(spec, execute=in_flight_cancel)
        specs.append(spec)
    in_flight_executor = SimulatedExecutor(ToolRegistry(specs), state)
    in_flight = in_flight_executor.execute(step, "task_2", cancel=lambda: cancel_flag[0])
    assert in_flight.status is ToolStatus.UNKNOWN_OUTCOME
    assert "in flight" in in_flight.message
    assert state.volume == 25
    assert in_flight_executor.in_flight is False
