"""Batch 7D: AgentTaskManager-level executor-spy coverage for tool families."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import ApprovalOutcome, TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import AppInfo, SimulationState


def action(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


def planned(tool: str, args: dict, depends_on: list[int] | None = None) -> dict:
    step: dict = {"tool": tool, "args": args}
    if depends_on:
        step["depends_on"] = depends_on
    return step


def execute_plan(
    text: str,
    steps: list[dict],
    *,
    state: SimulationState | None = None,
    approve: ApprovalOutcome = ApprovalOutcome.APPROVED,
    replies: list[str] | None = None,
):
    state = state if state is not None else SimulationState()
    plan_reply = action(*steps)
    provider = ScriptedProvider(replies if replies is not None else [plan_reply, plan_reply])
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    calls: list[tuple[str, dict]] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append(
            (
                step.tool,
                dict(resolved_args if resolved_args is not None else step.args),
            )
        )
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    events = run_task(manager, approve=approve)
    final = final_event(events)
    approvals = [event for event in events if event.kind == "approval"]
    manager.close()
    return final, task, calls, approvals, provider, state


def running_calculator_state() -> SimulationState:
    state = SimulationState()
    state.running_apps["calculator"] = AppInfo("calculator", "Calculator")
    state.active_app = "calculator"
    return state


# --------------------------------------------------------------------------- applications
def test_app_focus_valid_and_invalid_target_with_executor_spy() -> None:
    state = running_calculator_state()
    final, _task, calls, approvals, provider, _state = execute_plan(
        "Focus Calculator.",
        [planned("app.focus", {"app_id": "calculator"})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("app.focus", {"app_id": "calculator"})]
    assert approvals == []
    assert len(provider.requests) == 1

    bad_state = running_calculator_state()
    bad_final, _task, calls, approvals, provider, _state = execute_plan(
        "Focus Calculator.",
        [planned("app.focus", {"app_id": "notepad"})],
        state=bad_state,
    )
    assert bad_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert bad_state.active_app == "calculator"


def test_app_close_approval_target_binding_and_denial_with_executor_spy() -> None:
    state = running_calculator_state()
    final, _task, calls, approvals, _provider, state = execute_plan(
        "Close Calculator.",
        [planned("app.close", {"app_id": "calculator"})],
        state=state,
        approve=ApprovalOutcome.APPROVED,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("app.close", {"app_id": "calculator"})]
    assert len(approvals) == 1
    assert "calculator" not in state.running_apps

    denied_state = running_calculator_state()
    denied, _task, calls, approvals, _provider, denied_state = execute_plan(
        "Close Calculator.",
        [planned("app.close", {"app_id": "calculator"})],
        state=denied_state,
        approve=ApprovalOutcome.DENIED,
    )
    assert denied.state is TaskState.BLOCKED
    assert calls == []
    assert len(approvals) == 1
    assert "calculator" in denied_state.running_apps

    wrong_state = running_calculator_state()
    wrong_state.running_apps["notepad"] = AppInfo("notepad", "Notepad")
    wrong, _task, calls, approvals, _provider, _state = execute_plan(
        "Close Calculator.",
        [planned("app.close", {"app_id": "notepad"})],
        state=wrong_state,
    )
    assert wrong.state is TaskState.BLOCKED
    assert calls == []
    assert approvals == []
    assert set(wrong_state.running_apps) == {"calculator", "notepad"}


def test_app_open_and_focus_ordering_with_executor_spy() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        "Open Calculator and focus Calculator.",
        [
            planned("app.open", {"app_id": "calculator"}),
            planned("app.focus", {"app_id": "calculator"}),
        ],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [
        ("app.open", {"app_id": "calculator"}),
        ("app.focus", {"app_id": "calculator"}),
    ]
    assert approvals == []
    assert len(provider.requests) == 1
    assert state.active_app == "calculator"

    reversed_state = SimulationState()
    reversed_final, _task, calls, approvals, provider, _state = execute_plan(
        "Open Calculator and focus Calculator.",
        [
            planned("app.focus", {"app_id": "calculator"}),
            planned("app.open", {"app_id": "calculator"}),
        ],
        state=reversed_state,
    )
    assert reversed_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert reversed_state.running_apps == {}


def test_deterministic_open_ignores_model_plan_and_executes_once() -> None:
    replies = [action(planned("app.open", {"app_id": "notepad"}))]
    final, _task, calls, approvals, provider, state = execute_plan(
        "Open Calculator.",
        [planned("app.open", {"app_id": "notepad"})],
        replies=replies,
        state=SimulationState(),
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("app.open", {"app_id": "calculator"})]
    assert approvals == []
    assert provider.requests == []
    assert set(state.running_apps) == {"calculator"}


# --------------------------------------------------------------------------- browser search
def test_browser_search_valid_and_invalid_target_with_executor_spy() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        "Use the browser to search for python closures.",
        [planned("browser.search", {"query": "python closures"})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("browser.search", {"query": "python closures"})]
    assert approvals == []
    assert len(provider.requests) == 1
    assert state.tab_counter == 1

    bad_state = SimulationState()
    bad_final, _task, calls, approvals, provider, bad_state = execute_plan(
        "Use the browser to search for python closures.",
        [planned("browser.search", {"query": "other"})],
        state=bad_state,
    )
    assert bad_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert bad_state.tabs == {}


def test_browser_search_then_read_dependency_exact_resolved_calls() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        "Find information about Python tutorials and read the opened tab.",
        [
            planned("browser.search", {"query": "Python tutorials"}),
            planned(
                "browser.read",
                {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}},
                depends_on=[1],
            ),
        ],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [
        ("browser.search", {"query": "Python tutorials"}),
        ("browser.read", {"tab_id": "tab1"}),
    ]
    assert approvals == []
    assert len(provider.requests) == 1
    assert set(state.tabs) == {"tab1"}


def test_browser_open_wrong_url_rejected_with_zero_calls() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        "Open https://example.com in the browser.",
        [planned("browser.open", {"url": "https://bad.example"})],
        state=state,
    )
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert state.tabs == {}


# --------------------------------------------------------------------------- files list/search
def test_file_list_valid_and_unsafe_invalid_arguments_with_executor_spy() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        "List files in docs.",
        [planned("file.list", {"directory": "docs"})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("file.list", {"directory": "docs"})]
    assert approvals == []
    assert len(provider.requests) == 1
    assert set(state.files) == {"docs/readme.txt", "docs/notes.md", "data/report.csv"}

    bad_state = SimulationState()
    bad_final, _task, calls, approvals, provider, _state = execute_plan(
        "List files in docs.",
        [planned("file.list", {"directory": "../secret"})],
        state=bad_state,
    )
    assert bad_final.state is TaskState.WAITING_CLARIFICATION
    assert "could not turn that into a safe plan" in bad_final.message
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2


def test_file_search_valid_and_invalid_target_with_executor_spy() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        "Find files named readme.",
        [planned("file.search", {"query": "readme"})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("file.search", {"query": "readme"})]
    assert approvals == []
    assert len(provider.requests) == 1
    assert set(state.files) == {"docs/readme.txt", "docs/notes.md", "data/report.csv"}

    bad_state = SimulationState()
    bad_final, _task, calls, approvals, provider, bad_state = execute_plan(
        "Find files named readme.",
        [planned("file.search", {"query": "report"})],
        state=bad_state,
    )
    assert bad_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert set(bad_state.files) == {"docs/readme.txt", "docs/notes.md", "data/report.csv"}


# --------------------------------------------------------------------------- notes
def test_note_create_valid_invalid_and_overwrite_approval_with_executor_spy() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        "Create a note titled fresh with content hello.",
        [planned("note.create", {"title": "fresh", "content": "hello"})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("note.create", {"title": "fresh", "content": "hello"})]
    assert approvals == []
    assert len(provider.requests) == 1
    assert state.notes["fresh"].content == "hello"

    bad_state = SimulationState()
    bad_final, _task, calls, approvals, provider, bad_state = execute_plan(
        "Create a note titled fresh with content hello.",
        [planned("note.create", {"title": "other", "content": "hello"})],
        state=bad_state,
    )
    assert bad_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert "fresh" not in bad_state.notes
    assert "other" not in bad_state.notes

    overwrite_state = SimulationState()
    overwrite_final, _task, calls, approvals, _provider, overwrite_state = execute_plan(
        "Create a note titled shopping with content new list.",
        [planned("note.create", {"title": "shopping", "content": "new list"})],
        state=overwrite_state,
        approve=ApprovalOutcome.APPROVED,
    )
    assert overwrite_final.state is TaskState.COMPLETED
    assert calls == [("note.create", {"title": "shopping", "content": "new list"})]
    assert len(approvals) == 1
    assert overwrite_state.notes["shopping"].content == "new list"

    denied_state = SimulationState()
    denied, _task, calls, approvals, _provider, denied_state = execute_plan(
        "Create a note titled shopping with content new list.",
        [planned("note.create", {"title": "shopping", "content": "new list"})],
        state=denied_state,
        approve=ApprovalOutcome.DENIED,
    )
    assert denied.state is TaskState.BLOCKED
    assert calls == []
    assert len(approvals) == 1
    assert denied_state.notes["shopping"].content == "milk, eggs, chai"


def test_note_read_and_list_valid_invalid_and_missing_with_executor_spy() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, _state = execute_plan(
        "Read the note shopping.",
        [planned("note.read", {"title": "shopping"})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("note.read", {"title": "shopping"})]
    assert approvals == []
    assert len(provider.requests) == 1

    wrong_state = SimulationState()
    wrong_final, _task, calls, approvals, provider, _state = execute_plan(
        "Read the note shopping.",
        [planned("note.read", {"title": "ideas"})],
        state=wrong_state,
    )
    assert wrong_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2

    missing_state = SimulationState()
    missing, _task, calls, approvals, provider, _state = execute_plan(
        "Read the note missing.",
        [planned("note.read", {"title": "missing"})],
        state=missing_state,
    )
    assert missing.state is TaskState.FAILED
    assert "missing" in missing.message
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 1

    list_state = SimulationState()
    list_final, _task, calls, approvals, provider, _state = execute_plan(
        "List my notes.",
        [planned("note.list", {})],
        state=list_state,
    )
    assert list_final.state is TaskState.COMPLETED
    assert calls == [("note.list", {})]
    assert approvals == []
    assert len(provider.requests) == 1

    invalid_state = SimulationState()
    invalid, _task, calls, approvals, provider, _state = execute_plan(
        "List my notes.",
        [planned("note.list", {"title": "shopping"})],
        state=invalid_state,
    )
    assert invalid.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2


# --------------------------------------------------------------------------- system reads
@pytest.mark.parametrize(
    ("text", "tool"),
    [
        ("Show system status.", "system.status"),
        ("Check battery.", "system.battery"),
        ("Check memory usage.", "system.memory"),
    ],
)
def test_system_read_tools_execute_exactly_once_with_executor_spy(text: str, tool: str) -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, _state = execute_plan(
        text, [planned(tool, {})], state=state
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [(tool, {})]
    assert approvals == []
    assert provider.requests == []


def test_system_status_and_battery_deterministic_order_cannot_be_rewritten() -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, _state = execute_plan(
        "Show system status and check battery.",
        [planned("system.status", {}), planned("system.battery", {})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("system.status", {}), ("system.battery", {})]
    assert approvals == []
    assert provider.requests == []

    reversed_state = SimulationState()
    reversed_final, _task, calls, approvals, provider, _state = execute_plan(
        "Show system status and check battery.",
        [planned("system.battery", {}), planned("system.status", {})],
        state=reversed_state,
    )
    assert reversed_final.state is TaskState.COMPLETED
    assert calls == [("system.status", {}), ("system.battery", {})]
    assert approvals == []
    assert provider.requests == []


# --------------------------------------------------------------------------- system controls
@pytest.mark.parametrize(
    ("text", "tool", "args", "attr", "value"),
    [
        ("Set volume to 25.", "system.volume", {"value": 25}, "volume", 25),
        ("Set brightness to 40.", "system.brightness", {"value": 40}, "brightness", 40),
        (
            "Can you adjust brightness to 40?",
            "system.brightness",
            {"value": 40},
            "brightness",
            40,
        ),
    ],
)
def test_system_control_single_tools_execute_exactly_once_with_executor_spy(
    text: str, tool: str, args: dict, attr: str, value: int
) -> None:
    state = SimulationState()
    final, _task, calls, approvals, _provider, state = execute_plan(
        text, [planned(tool, args)], state=state
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [(tool, args)]
    assert approvals == []
    assert getattr(state, attr) == value


def test_system_brightness_invalid_value_and_out_of_range_rejected_with_zero_calls() -> None:
    state = SimulationState()
    wrong, _task, calls, approvals, provider, state = execute_plan(
        "Can you adjust brightness to 40?",
        [planned("system.brightness", {"value": 50})],
        state=state,
    )
    assert wrong.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert state.brightness == 70

    out_state = SimulationState()
    out, _task, calls, approvals, provider, _state = execute_plan(
        "Can you adjust brightness to 40?",
        [planned("system.brightness", {"value": 150})],
        state=out_state,
    )
    assert out.state is TaskState.WAITING_CLARIFICATION
    assert "could not turn that into a safe plan" in out.message
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert out_state.brightness == 70


def test_system_volume_and_brightness_ordering_and_target_binding_with_executor_spy() -> None:
    text = "I want the volume at 25 and brightness at 40."
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        text,
        [
            planned("system.volume", {"value": 25}),
            planned("system.brightness", {"value": 40}),
        ],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [
        ("system.volume", {"value": 25}),
        ("system.brightness", {"value": 40}),
    ]
    assert approvals == []
    assert len(provider.requests) == 1
    assert (state.volume, state.brightness) == (25, 40)

    reversed_state = SimulationState()
    reversed_final, _task, calls, approvals, provider, _state = execute_plan(
        text,
        [
            planned("system.brightness", {"value": 40}),
            planned("system.volume", {"value": 25}),
        ],
        state=reversed_state,
    )
    assert reversed_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert (reversed_state.volume, reversed_state.brightness) == (50, 70)

    wrong_state = SimulationState()
    wrong_final, _task, calls, approvals, provider, _state = execute_plan(
        text,
        [
            planned("system.volume", {"value": 30}),
            planned("system.brightness", {"value": 40}),
        ],
        state=wrong_state,
    )
    assert wrong_final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert (wrong_state.volume, wrong_state.brightness) == (50, 70)


# --------------------------------------------------------------------------- system power
@pytest.mark.parametrize(
    ("text", "tool", "attr", "value"),
    [
        ("Lock my computer.", "system.lock", "locked", True),
        ("Shut down my computer.", "system.shutdown", "power_request", "shutdown"),
        ("Restart my computer.", "system.restart", "power_request", "restart"),
    ],
)
def test_system_power_tools_require_approval_with_executor_spy(
    text: str, tool: str, attr: str, value: object
) -> None:
    approved_state = SimulationState()
    final, _task, calls, approvals, provider, approved_state = execute_plan(
        text,
        [planned(tool, {})],
        state=approved_state,
        approve=ApprovalOutcome.APPROVED,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [(tool, {})]
    assert len(approvals) == 1
    assert len(provider.requests) == 1
    assert getattr(approved_state, attr) == value

    denied_state = SimulationState()
    denied, _task, calls, approvals, provider, denied_state = execute_plan(
        text,
        [planned(tool, {})],
        state=denied_state,
        approve=ApprovalOutcome.DENIED,
    )
    assert denied.state is TaskState.BLOCKED
    assert calls == []
    assert len(approvals) == 1
    assert len(provider.requests) == 1
    assert getattr(denied_state, attr) != value


@pytest.mark.parametrize(
    ("text", "tool"),
    [
        ("Lock my computer.", "system.shutdown"),
        ("Shut down my computer.", "system.restart"),
        ("Restart my computer.", "system.shutdown"),
    ],
)
def test_system_power_wrong_tool_rejected_before_approval_or_execution(
    text: str, tool: str
) -> None:
    state = SimulationState()
    final, _task, calls, approvals, provider, state = execute_plan(
        text, [planned(tool, {})], state=state
    )
    assert final.state is TaskState.BLOCKED
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 1
    assert state.locked is False
    assert state.power_request is None
