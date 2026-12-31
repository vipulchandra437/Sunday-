"""Batch 7C: static resource preflight for simulated files and browser tabs."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import (
    ActionPlan,
    ActionStep,
    ApprovalOutcome,
    StepStatus,
    TaskState,
)
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import BrowserTab, SimulationState, VirtualFile


def action(*steps: dict) -> str:
    return json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": list(steps),
        }
    )


def planned(tool: str, args: dict, depends_on: list[int] | None = None) -> dict:
    step: dict = {"tool": tool, "args": args}
    if depends_on:
        step["depends_on"] = depends_on
    return step


def state_view(state: SimulationState) -> dict:
    return {
        "snapshot": state.snapshot(),
        "trashed": sorted(state.trashed),
        "tab_counter": state.tab_counter,
        "files": {key: value.content for key, value in state.files.items()},
        "tabs": {key: (value.url, value.title, value.content) for key, value in state.tabs.items()},
        "notes": {key: value.content for key, value in state.notes.items()},
    }


def execute_plan(
    text: str,
    steps: list[dict] | None = None,
    *,
    state: SimulationState | None = None,
    approve: ApprovalOutcome = ApprovalOutcome.APPROVED,
):
    state = state if state is not None else SimulationState()
    provider = ScriptedProvider([] if steps is None else [action(*steps)])
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    calls: list[tuple[str, object]] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append((step.tool, resolved_args))
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    events = run_task(manager, approve=approve)
    final = final_event(events)
    approvals = [event for event in events if event.kind == "approval"]
    manager.close()
    return task, final, events, calls, provider, approvals, state


def test_calculator_and_missing_file_has_zero_executor_calls() -> None:
    task, final, _events, calls, provider, approvals, state = execute_plan(
        "Open Calculator and read missing.txt."
    )
    assert final.state is TaskState.FAILED
    assert "missing.txt" in final.message
    assert calls == []
    assert provider.requests == []
    assert approvals == []
    assert "calculator" not in state.running_apps
    assert all(step.result is None for step in task.steps)


def test_two_reads_with_missing_second_file_has_zero_executor_calls() -> None:
    before_state = SimulationState()
    task, final, _events, calls, provider, approvals, state = execute_plan(
        "Read docs/readme.txt and read missing.txt."
    )
    assert final.state is TaskState.FAILED
    assert "missing.txt" in final.message
    assert calls == []
    assert provider.requests == []
    assert approvals == []
    assert all(step.result is None for step in task.steps)
    assert state_view(state) == state_view(before_state)


@pytest.mark.parametrize(
    ("text", "steps"),
    [
        (
            "Rename missing.txt to x.txt.",
            [planned("file.rename", {"path": "missing.txt", "new_name": "x.txt"})],
        ),
        (
            "Move missing.txt to data.",
            [planned("file.move", {"path": "missing.txt", "destination": "data"})],
        ),
        ("Delete missing.txt.", [planned("file.trash", {"path": "missing.txt"})]),
    ],
)
def test_missing_source_for_file_mutation_rejected_before_approval(
    text: str, steps: list[dict]
) -> None:
    before_state = SimulationState()
    _task, final, _events, calls, _provider, approvals, state = execute_plan(text, steps)
    assert final.state is TaskState.FAILED
    assert "missing.txt" in final.message
    assert calls == []
    assert approvals == []
    assert state.trashed == {}
    assert state_view(state) == state_view(before_state)


def test_rename_destination_collision_rejected_before_approval_or_execution() -> None:
    before_state = SimulationState()
    _task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Rename docs/readme.txt to notes.md.",
        [planned("file.rename", {"path": "docs/readme.txt", "new_name": "notes.md"})],
    )
    assert final.state is TaskState.FAILED
    assert "already exists" in final.message
    assert calls == []
    assert approvals == []
    assert state_view(state) == state_view(before_state)


def test_move_destination_collision_rejected_before_approval_or_execution() -> None:
    state = SimulationState()
    state.files["archive/readme.txt"] = VirtualFile("archive/readme.txt", "existing")
    before = state_view(state)
    _task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Move docs/readme.txt to archive.",
        [planned("file.move", {"path": "docs/readme.txt", "destination": "archive"})],
        state=state,
    )
    assert final.state is TaskState.FAILED
    assert "already exists" in final.message
    assert calls == []
    assert approvals == []
    assert state_view(state) == before


def test_trash_then_read_removed_file_rejected_before_approval_or_execution() -> None:
    before_state = SimulationState()
    _task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Delete docs/readme.txt and read docs/readme.txt.",
        [
            planned("file.trash", {"path": "docs/readme.txt"}),
            planned("file.read", {"path": "docs/readme.txt"}),
        ],
    )
    assert final.state is TaskState.FAILED
    assert calls == []
    assert approvals == []
    assert state.trashed == {}
    assert state_view(state) == state_view(before_state)


def test_create_then_read_valid_dependency_executes() -> None:
    task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Create a file audit.txt with content x and read audit.txt.",
        [
            planned("file.create", {"path": "audit.txt", "content": "x"}),
            planned("file.read", {"path": "audit.txt"}),
        ],
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [
        ("file.create", {"path": "audit.txt", "content": "x"}),
        ("file.read", {"path": "audit.txt"}),
    ]
    assert [step.status for step in task.steps] == [StepStatus.VERIFIED, StepStatus.VERIFIED]
    assert approvals == []
    assert state.files["audit.txt"].content == "x"


def test_rename_then_read_new_path_valid_dependency_executes() -> None:
    task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Rename docs/readme.txt to archive.txt and read docs/archive.txt.",
        [
            planned("file.rename", {"path": "docs/readme.txt", "new_name": "archive.txt"}),
            planned("file.read", {"path": "docs/archive.txt"}),
        ],
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [
        ("file.rename", {"path": "docs/readme.txt", "new_name": "archive.txt"}),
        ("file.read", {"path": "docs/archive.txt"}),
    ]
    assert [step.status for step in task.steps] == [StepStatus.VERIFIED, StepStatus.VERIFIED]
    assert len(approvals) == 1
    assert "docs/readme.txt" not in state.files
    assert state.files["docs/archive.txt"].content == "SUNDAY simulation workspace."


def test_move_then_read_new_path_valid_dependency_executes() -> None:
    task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Move docs/readme.txt to data and read data/readme.txt.",
        [
            planned("file.move", {"path": "docs/readme.txt", "destination": "data"}),
            planned("file.read", {"path": "data/readme.txt"}),
        ],
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [
        ("file.move", {"path": "docs/readme.txt", "destination": "data"}),
        ("file.read", {"path": "data/readme.txt"}),
    ]
    assert [step.status for step in task.steps] == [StepStatus.VERIFIED, StepStatus.VERIFIED]
    assert len(approvals) == 1
    assert "docs/readme.txt" not in state.files
    assert state.files["data/readme.txt"].content == "SUNDAY simulation workspace."


def test_existing_browser_tab_can_be_read() -> None:
    state = SimulationState()
    state.tabs["tab1"] = BrowserTab("tab1", "https://example.com", "Example", "content")
    state.tab_counter = 1
    before = state_view(state)
    task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Read tab1.",
        [planned("browser.read", {"tab_id": "tab1"})],
        state=state,
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("browser.read", {"tab_id": "tab1"})]
    assert [step.status for step in task.steps] == [StepStatus.VERIFIED]
    assert approvals == []
    assert state_view(state) == before


def test_missing_explicit_browser_tab_rejected_before_execution() -> None:
    before_state = SimulationState()
    _task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Read tab9.",
        [planned("browser.read", {"tab_id": "tab9"})],
    )
    assert final.state is TaskState.FAILED
    assert "tab9" in final.message
    assert calls == []
    assert approvals == []
    assert state_view(state) == state_view(before_state)


@pytest.mark.parametrize(
    ("tool", "text"),
    [
        ("browser.read", "Open https://example.com and read the opened tab."),
        ("browser.summarize", "Open https://example.com and summarize the opened tab."),
    ],
)
def test_open_then_typed_dependency_executes(tool: str, text: str) -> None:
    task, final, _events, calls, _provider, approvals, state = execute_plan(
        text,
        [
            planned("browser.open", {"url": "https://example.com"}),
            planned(
                tool,
                {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}},
                depends_on=[1],
            ),
        ],
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [
        ("browser.open", {"url": "https://example.com"}),
        (tool, {"tab_id": "tab1"}),
    ]
    assert [step.status for step in task.steps] == [StepStatus.VERIFIED, StepStatus.VERIFIED]
    assert approvals == []
    assert sorted(state.tabs) == ["tab1"]
    assert state.tabs["tab1"].url == "https://example.com"


@pytest.mark.parametrize("tab_id", ["tab1", "tab9"])
def test_open_tab_does_not_authorize_guessed_or_unrelated_tab_id(tab_id: str) -> None:
    before_state = SimulationState()
    _task, final, _events, calls, _provider, approvals, state = execute_plan(
        f"Open https://example.com and read {tab_id}.",
        [
            planned("browser.open", {"url": "https://example.com"}),
            planned("browser.read", {"tab_id": tab_id}),
        ],
    )
    assert final.state is TaskState.FAILED
    assert tab_id in final.message
    assert calls == []
    assert approvals == []
    assert state_view(state) == state_view(before_state)


def test_preflight_does_not_mutate_simulation_state() -> None:
    state = SimulationState()
    manager = AgentTaskManager(Settings(provider="mock"), ScriptedProvider([]), state=state)
    try:
        before = state_view(state)
        valid = ActionPlan(
            plan_id="plan_valid",
            steps=[
                ActionStep(
                    action_id="act_1",
                    tool="file.create",
                    args={"path": "audit.txt", "content": "x"},
                ),
                ActionStep(action_id="act_2", tool="file.read", args={"path": "audit.txt"}),
                ActionStep(
                    action_id="act_3",
                    tool="file.rename",
                    args={"path": "docs/readme.txt", "new_name": "archive.txt"},
                ),
                ActionStep(
                    action_id="act_4",
                    tool="file.read",
                    args={"path": "docs/archive.txt"},
                ),
                ActionStep(
                    action_id="act_5",
                    tool="file.trash",
                    args={"path": "docs/notes.md"},
                ),
            ],
        )
        assert manager._preflight_resources(valid) is None
        assert state_view(state) == before

        invalid = ActionPlan(
            plan_id="plan_invalid",
            steps=[
                ActionStep(
                    action_id="act_1",
                    tool="file.trash",
                    args={"path": "docs/readme.txt"},
                ),
                ActionStep(
                    action_id="act_2",
                    tool="file.read",
                    args={"path": "docs/readme.txt"},
                ),
            ],
        )
        assert manager._preflight_resources(invalid) is not None
        assert state_view(state) == before
    finally:
        manager.close()


def test_valid_trash_still_requires_approval() -> None:
    task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Delete docs/readme.txt.",
        [planned("file.trash", {"path": "docs/readme.txt"})],
    )
    assert final.state is TaskState.COMPLETED
    assert len(approvals) == 1
    assert calls == [("file.trash", {"path": "docs/readme.txt"})]
    assert [step.status for step in task.steps] == [StepStatus.VERIFIED]
    assert "docs/readme.txt" in state.trashed


def test_denied_trash_executes_nothing() -> None:
    before_state = SimulationState()
    _task, final, _events, calls, _provider, approvals, state = execute_plan(
        "Delete docs/readme.txt.",
        [planned("file.trash", {"path": "docs/readme.txt"})],
        approve=ApprovalOutcome.DENIED,
    )
    assert final.state is TaskState.BLOCKED
    assert len(approvals) == 1
    assert calls == []
    assert state.trashed == {}
    assert state_view(state) == state_view(before_state)
