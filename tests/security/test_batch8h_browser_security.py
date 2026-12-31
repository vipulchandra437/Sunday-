"""Batch 8H Task C: browser reference-binding security audit regressions.

Covers binder edge cases not already locked by test_batch8g_dependency_binding.py and
test_batch8a_browser_dependency.py: wildcards without a valid producer, unrelated
producers, explicit ids, multiple producers, literal content, typed-ref shape, and
dependent-step skip when a prerequisite fails.
"""

from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.errors import PlanValidationError
from sunday.core.planner import StructuredPlanner, bind_implicit_browser_tabs
from sunday.core.registry import build_default_registry
from sunday.core.schemas import (
    ActionPlan,
    ActionStep,
    ResultRef,
    StepStatus,
    TaskState,
    ToolResult,
    ToolStatus,
)
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


def _plan(*steps: tuple[str, dict]) -> ActionPlan:
    return ActionPlan(
        plan_id="p8hc",
        steps=[
            ActionStep(action_id=f"a{i}", tool=tool, args=args)
            for i, (tool, args) in enumerate(steps, 1)
        ],
    )


def _action_json(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


def test_wildcard_without_producer_is_not_bound() -> None:
    plan = _plan(("browser.read", {"tab_id": "*"}))
    assert bind_implicit_browser_tabs(plan, set(), "read the tab") == 0
    assert plan.steps[0].args["tab_id"] == "*"  # preflight rejects the unknown tab


def test_wildcard_is_not_bound_to_unrelated_non_browser_producer() -> None:
    plan = _plan(
        ("note.create", {"title": "t", "content": "c"}),
        ("browser.read", {"tab_id": "*"}),
    )
    assert bind_implicit_browser_tabs(plan, set(), "read the tab") == 0
    assert plan.steps[1].args["tab_id"] == "*"


def test_explicit_nonexistent_named_tab_is_never_rebound() -> None:
    plan = _plan(
        ("browser.open", {"url": "https://example.com"}),
        ("browser.read", {"tab_id": "tab7"}),
    )
    request = "Open https://example.com and read tab7."
    assert bind_implicit_browser_tabs(plan, set(), request) == 0
    assert plan.steps[1].args["tab_id"] == "tab7"
    assert plan.steps[1].depends_on == []


def test_multiple_producers_bind_nearest_for_implicit_tab() -> None:
    plan = _plan(
        ("browser.open", {"url": "https://a.example"}),
        ("browser.search", {"query": "q"}),
        ("browser.summarize", {"tab_id": "current"}),
    )
    assert bind_implicit_browser_tabs(plan, set(), "search and summarize the tab") == 1
    assert plan.steps[2].args["tab_id"] == {"$ref": {"step": 2, "field": "tab_id"}}
    assert plan.steps[1].action_id in plan.steps[2].depends_on


def test_tab_text_inside_note_content_is_not_a_browser_target() -> None:
    plan = _plan(("note.create", {"title": "t", "content": "remember tab1 later"}))
    assert bind_implicit_browser_tabs(plan, set(), "write a note") == 0
    assert plan.steps[0].args["content"] == "remember tab1 later"


def test_result_ref_has_no_task_or_session_scope() -> None:
    ref = ResultRef(step=1, field="tab_id")
    assert ref.step == 1
    with pytest.raises(ValidationError):
        ResultRef.model_validate({"step": 1, "field": "tab_id", "task_id": "other"})


def test_reference_to_unknown_output_field_is_rejected() -> None:
    registry = build_default_registry()
    planner = StructuredPlanner(ScriptedProvider([]), Settings(provider="mock"), registry)
    producer = ActionStep(action_id="p1", tool="browser.open", args={"url": "https://e.example"})
    bad_ref = {"$ref": {"step": 1, "field": "content"}}  # browser.open outputs tab_id/url/title
    with pytest.raises(PlanValidationError):
        planner._check_refs(bad_ref, 2, [producer])


def test_dependent_browser_step_skips_when_prerequisite_fails() -> None:
    text = "Open https://example.com and then read the tab."
    reply = _action_json(
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        {"tool": "browser.read", "args": {"tab_id": "tab1"}},
    )
    state = SimulationState()
    manager = AgentTaskManager(
        Settings(provider="mock"), ScriptedProvider([reply, reply]), state=state
    )
    executed: list[str] = []
    real = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        if step.tool == "browser.open":
            executed.append(step.tool)
            return ToolResult(
                task_id=task_id,
                action_id=step.action_id,
                tool=step.tool,
                status=ToolStatus.SIMULATED_FAILURE,
                message="forced prerequisite failure",
            )
        executed.append(step.tool)
        return real(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    final = final_event(run_task(manager, approve=None))
    manager.close()

    assert executed == ["browser.open"]  # read never dispatched
    read_record = task.steps[1]
    assert read_record.status is StepStatus.SKIPPED
    assert final.state is not TaskState.COMPLETED
    assert state.tabs == {}
