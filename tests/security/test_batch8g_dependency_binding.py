"""Batch 8G / B8F-PLAN-001: dependent browser steps bind to the producer's tab.

Batch 8F live runs showed complete open+read/summarize plans failing before any
execution with "Browser tab ... does not exist" because the planner emits a
placeholder tab id. The trusted binder rewrites that placeholder into a typed
``$ref`` to the preceding open/search step; execution then resolves the real
runtime tab id. These tests prove the positive flow executes and verifies, and
that unknown tabs without an in-plan producer are still rejected.
"""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.planner import bind_implicit_browser_tabs
from sunday.core.schemas import ActionPlan, ActionStep, TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


def _plan(*steps: dict) -> ActionPlan:
    return ActionPlan(
        plan_id="p1",
        steps=[
            ActionStep(action_id=f"a{i}", tool=s["tool"], args=dict(s["args"]))
            for i, s in enumerate(steps, start=1)
        ],
    )


def _action_json(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


# --------------------------------------------------------------------------- unit


IMPLICIT_REQUEST = "Open https://example.com and then read the tab."


def test_placeholder_tab_is_bound_to_preceding_open() -> None:
    plan = _plan(
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        {"tool": "browser.read", "args": {"tab_id": "tab1"}},
    )
    rewritten = bind_implicit_browser_tabs(plan, set(), IMPLICIT_REQUEST)
    assert rewritten == 1
    consumer = plan.steps[1]
    assert consumer.args["tab_id"] == {"$ref": {"step": 1, "field": "tab_id"}}
    assert plan.steps[0].action_id in consumer.depends_on


def test_explicitly_named_tab_id_is_never_rebound() -> None:
    # The user named the id ("read tab1"); opening a page must not authorize that id.
    plan = _plan(
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        {"tool": "browser.read", "args": {"tab_id": "tab1"}},
    )
    request = "Open https://example.com and read tab1."
    assert bind_implicit_browser_tabs(plan, set(), request) == 0
    assert plan.steps[1].args["tab_id"] == "tab1"
    assert plan.steps[1].depends_on == []


def test_concrete_id_without_implicit_request_cue_is_not_bound() -> None:
    plan = _plan(
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        {"tool": "browser.read", "args": {"tab_id": "tab1"}},
    )
    assert bind_implicit_browser_tabs(plan, set(), "Read the first result.") == 0
    assert plan.steps[1].args["tab_id"] == "tab1"


def test_wildcard_and_current_placeholders_are_bound() -> None:
    for placeholder in ("*", "current", "latest", "this tab"):
        plan = _plan(
            {"tool": "browser.search", "args": {"query": "python asyncio"}},
            {"tool": "browser.summarize", "args": {"tab_id": placeholder}},
        )
        assert bind_implicit_browser_tabs(plan, set()) == 1, placeholder
        assert plan.steps[1].args["tab_id"] == {"$ref": {"step": 1, "field": "tab_id"}}


def test_real_existing_tab_is_left_untouched() -> None:
    plan = _plan({"tool": "browser.read", "args": {"tab_id": "tab3"}})
    assert bind_implicit_browser_tabs(plan, {"tab3"}) == 0
    assert plan.steps[0].args["tab_id"] == "tab3"


def test_unknown_tab_without_producer_is_not_invented() -> None:
    plan = _plan({"tool": "browser.read", "args": {"tab_id": "tab9"}})
    assert bind_implicit_browser_tabs(plan, set()) == 0
    assert plan.steps[0].args["tab_id"] == "tab9"  # preflight rejects it


def test_existing_reference_is_not_rewritten() -> None:
    ref = {"$ref": {"step": 1, "field": "tab_id"}}
    plan = _plan(
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        {"tool": "browser.read", "args": {"tab_id": ref}},
    )
    assert bind_implicit_browser_tabs(plan, set()) == 0
    assert plan.steps[1].args["tab_id"] == ref


def test_nearest_producer_is_used_when_multiple_tabs() -> None:
    plan = _plan(
        {"tool": "browser.open", "args": {"url": "https://a.example"}},
        {"tool": "browser.open", "args": {"url": "https://b.example"}},
        {"tool": "browser.read", "args": {"tab_id": "tab2"}},
    )
    bind_implicit_browser_tabs(plan, set(), "Open both and read the tab.")
    assert plan.steps[2].args["tab_id"] == {"$ref": {"step": 2, "field": "tab_id"}}


# --------------------------------------------------------------------- pipeline


@pytest.mark.parametrize(
    ("case_id", "text", "producer", "consumer_tool"),
    [
        (
            "EN039",
            "Open https://example.com and then read the tab.",
            {"tool": "browser.open", "args": {"url": "https://example.com"}},
            "browser.read",
        ),
        (
            "EN040",
            "Open https://docs.python.org and then summarize the tab.",
            {"tool": "browser.open", "args": {"url": "https://docs.python.org"}},
            "browser.summarize",
        ),
        (
            "HI039",
            "https://example.com खोलो और फिर टैब पढ़ो।",
            {"tool": "browser.open", "args": {"url": "https://example.com"}},
            "browser.read",
        ),
        (
            "HG039",
            "https://example.com kholo aur phir tab padho.",
            {"tool": "browser.open", "args": {"url": "https://example.com"}},
            "browser.read",
        ),
    ],
)
def test_dependent_browser_plan_executes_and_verifies(
    case_id: str, text: str, producer: dict, consumer_tool: str
) -> None:
    consumer = {"tool": consumer_tool, "args": {"tab_id": "tab1"}}
    reply = _action_json(producer, consumer)
    provider = ScriptedProvider([reply, reply])
    state = SimulationState()
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    executed: list[tuple[str, dict]] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        executed.append((step.tool, dict(resolved_args or step.args)))
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    events = run_task(manager)
    final = final_event(events)
    manager.close()

    assert final.state is TaskState.COMPLETED, (case_id, final.message)
    assert [tool for tool, _ in executed] == [producer["tool"], consumer_tool], case_id
    # The consumer received the real runtime tab id produced by step 1.
    assert executed[1][1]["tab_id"] == "tab1", (case_id, executed)
    assert "tab1" in state.tabs, case_id
    assert len(state.tabs) == 1, case_id
    assert all(step.result is not None for step in task.steps), case_id
    assert all(step.verification and step.verification.verified for step in task.steps), case_id
    # The persisted plan carries the typed dependency, not a guessed literal.
    assert task.plan is not None
    assert task.plan.steps[1].args["tab_id"] == {"$ref": {"step": 1, "field": "tab_id"}}


def test_unknown_tab_without_producer_executes_nothing() -> None:
    text = "Read the current browser tab."
    reply = _action_json({"tool": "browser.read", "args": {"tab_id": "tab9"}})
    provider = ScriptedProvider([reply, reply])
    state = SimulationState()
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append(step.tool)
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    events = run_task(manager)
    final = final_event(events)
    manager.close()

    assert final.state in (TaskState.FAILED, TaskState.WAITING_CLARIFICATION)
    assert calls == []
    assert state.tabs == {}
    assert all(step.result is None for step in task.steps)
