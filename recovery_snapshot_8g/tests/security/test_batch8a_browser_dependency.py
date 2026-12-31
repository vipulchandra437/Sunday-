"""Batch 8A / EXEC-002: incomplete dependent browser plans never execute."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import ApprovalOutcome, StepStatus, TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState

DEPENDENCY_CASES = [
    (
        "EN039",
        "Open https://example.com and then read the tab.",
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        "missing a requested action: browser read",
    ),
    (
        "EN040",
        "Open https://docs.python.org and then summarize the tab.",
        {"tool": "browser.open", "args": {"url": "https://docs.python.org"}},
        "missing a requested action: browser summarize",
    ),
    (
        "HI039",
        "https://example.com खोलो और फिर टैब पढ़ो।",
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        "missing a requested action: browser read",
    ),
    (
        "HI040",
        "https://docs.python.org खोलो और फिर tab summarize karo।",
        {"tool": "browser.open", "args": {"url": "https://docs.python.org"}},
        "missing a requested action: browser summarize",
    ),
    (
        "HG039",
        "https://example.com kholo aur phir tab padho.",
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        "missing a requested action: browser read",
    ),
    (
        "HG040",
        "python asyncio search karo aur tab summarize karo.",
        {"tool": "browser.search", "args": {"query": "python asyncio"}},
        "missing a requested action: browser summarize",
    ),
]


def action(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


def state_view(state: SimulationState) -> dict:
    return {
        "snapshot": state.snapshot(),
        "trashed": sorted(state.trashed),
        "tab_counter": state.tab_counter,
        "files": {key: value.content for key, value in state.files.items()},
        "tabs": {key: (value.url, value.title, value.content) for key, value in state.tabs.items()},
        "notes": {key: value.content for key, value in state.notes.items()},
    }


def run_incomplete(text: str, steps: list[dict]):
    state = SimulationState()
    before = state_view(state)
    provider = ScriptedProvider([action(*steps), action(*steps)])
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    calls: list[tuple[str, object]] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append((step.tool, resolved_args))
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    events = run_task(manager, approve=ApprovalOutcome.APPROVED)
    final = final_event(events)
    approvals = [event for event in events if event.kind == "approval"]
    manager.close()
    return task, final, calls, approvals, provider, before, state_view(state)


@pytest.mark.parametrize(("case_id", "text", "first_step", "missing"), DEPENDENCY_CASES)
def test_incomplete_dependent_browser_plan_is_never_executed(
    case_id: str,
    text: str,
    first_step: dict,
    missing: str,
) -> None:
    task, final, calls, approvals, provider, before, after = run_incomplete(text, [first_step])
    assert final.state is TaskState.WAITING_CLARIFICATION, case_id
    assert missing in final.message, (case_id, final.message)
    assert calls == [], case_id
    assert approvals == [], case_id
    assert len(provider.requests) == 2, case_id  # initial plan + one bounded repair
    assert all(step.result is None for step in task.steps), case_id
    assert all(step.status is not StepStatus.VERIFIED for step in task.steps), case_id
    assert after == before, case_id


def test_approval_cannot_bypass_incomplete_browser_plan() -> None:
    text = "Open https://example.com and then read the tab and lock my computer."
    steps = [
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        {"tool": "system.lock", "args": {}},
    ]
    task, final, calls, approvals, provider, before, after = run_incomplete(text, steps)
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert "missing a requested action: browser read" in final.message
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert all(step.result is None for step in task.steps)
    assert after == before
