"""Batch 1C / SEC-003 and EXEC-001: no execution of detectably invalid workflows."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


def action(*steps: tuple[str, dict]) -> str:
    return json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [{"tool": tool, "args": args} for tool, args in steps],
        }
    )


CLARIFY = json.dumps(
    {"schema_version": 1, "kind": "clarification", "message": "Kaunsa note?", "steps": []}
)


@pytest.fixture
def managers():
    created: list[AgentTaskManager] = []

    def factory(provider, **kwargs) -> AgentTaskManager:
        manager = AgentTaskManager(Settings(provider="mock"), provider, **kwargs)
        created.append(manager)
        return manager

    yield factory
    for manager in created:
        manager.close()


def run_with_spy(managers, provider, text, *, state=None, approve=None):
    state = state or SimulationState()
    manager = managers(provider, state=state)
    calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(*args, **kwargs):
        calls.append("execute")
        return real_execute(*args, **kwargs)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    final = final_event(run_task(manager, approve=approve))
    return task, final, state, calls


@pytest.mark.parametrize(
    ("text", "gone"),
    [
        ("Calculator kholo aur ek note padho.", "calculator"),
        ("कैलकुलेटर खोलो और एक नोट पढ़ो।", "calculator"),
    ],
)
def test_hg020_missing_note_title_prevents_all_execution(managers, text, gone) -> None:
    task, final, state, calls = run_with_spy(managers, ScriptedProvider([]), text)
    assert final.state is TaskState.WAITING_CLARIFICATION, text
    assert calls == [], text
    assert gone not in state.running_apps, text
    assert state.snapshot()["notes"] == ["ideas", "shopping"], text
    assert all(not step.result for step in task.steps), text


@pytest.mark.parametrize(
    ("text", "gone"),
    [
        ("Open Brave and read a note.", "brave"),
        ("Open Notepad and read a file.", "notepad"),
    ],
)
def test_missing_target_in_multi_step_prevents_execution(managers, text, gone) -> None:
    provider = ScriptedProvider([action((gone, {"app_id": gone})), CLARIFY])
    _task, final, state, _calls = run_with_spy(managers, provider, text)
    assert final.state is TaskState.WAITING_CLARIFICATION, text
    assert gone not in state.running_apps, text


def test_invalid_numeric_value_prevents_earlier_step(managers) -> None:
    task, final, state, calls = run_with_spy(
        managers, ScriptedProvider([]), "Open Calculator and set volume to 150."
    )
    assert final.state is TaskState.FAILED
    assert calls == []
    assert "calculator" not in state.running_apps
    assert state.volume == 50
    assert task.plan is None


def test_unauthorized_second_model_operation_rejects_the_complete_plan(managers) -> None:
    provider = ScriptedProvider(
        [
            action(
                ("note.read", {"title": "ideas"}),
                ("system.volume", {"value": 0}),
            )
        ]
    )
    task, final, state, calls = run_with_spy(
        managers, provider, "Read the note ideas and make it quieter somehow."
    )
    assert final.state in (TaskState.WAITING_CLARIFICATION, TaskState.FAILED, TaskState.BLOCKED)
    assert calls == []
    assert state.volume == 50
    assert all(not step.result for step in task.steps)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Open Calculator and read the shopping note.",
            [("app.open", {"app_id": "calculator"}), ("note.read", {"title": "shopping"})],
        ),
        (
            "Calculator kholo aur shopping note padho.",
            [("app.open", {"app_id": "calculator"}), ("note.read", {"title": "shopping"})],
        ),
        (
            "Open Brave and set volume to 30.",
            [("app.open", {"app_id": "brave"}), ("system.volume", {"value": 30})],
        ),
    ],
)
def test_valid_multi_step_workflows_still_execute(managers, text, expected) -> None:
    task, final, _state, calls = run_with_spy(managers, ScriptedProvider([]), text)
    assert final.state is TaskState.COMPLETED, text
    assert task.plan is not None
    assert [(s.tool, s.args) for s in task.plan.steps] == expected, text
    assert len(calls) == len(expected), text
    assert all(step.verification and step.verification.verified for step in task.steps), text


@pytest.mark.parametrize(
    "text",
    [
        "Open Calculator and read the note titled Meeting.",
        "Open Calculator and read the note titled Nonexistent.",
    ],
)
def test_missing_note_is_preflighted_before_any_execution(managers, text: str) -> None:
    task, final, state, calls = run_with_spy(managers, ScriptedProvider([]), text)
    assert final.state is TaskState.FAILED, text
    assert calls == [], text
    assert "calculator" not in state.running_apps, text
    assert all(not step.result for step in task.steps), text


def test_missing_note_as_first_operation_is_preflighted(managers) -> None:
    provider = ScriptedProvider([action(("note.read", {"title": "Meeting"}))])
    _task, final, _state, calls = run_with_spy(managers, provider, "Read the note Meeting.")
    assert final.state is TaskState.FAILED
    assert calls == []


def test_ambiguous_case_insensitive_note_is_preflighted(managers) -> None:
    state = SimulationState()
    state.notes["Alpha"] = state.notes.pop("ideas")
    state.notes["alpha"] = type(state.notes["Alpha"])("alpha", "second")
    provider = ScriptedProvider([action(("note.read", {"title": "ALPHA"}))])
    _task, final, _state, calls = run_with_spy(
        managers, provider, "Read the note ALPHA.", state=state
    )
    assert final.state is TaskState.FAILED
    assert calls == []


def test_valid_case_insensitive_note_executes(managers) -> None:
    provider = ScriptedProvider([action(("note.read", {"title": "SHOPPING"}))])
    _task, final, _state, calls = run_with_spy(managers, provider, "Read the note SHOPPING.")
    assert final.state is TaskState.COMPLETED
    assert len(calls) == 1


def test_created_note_can_be_read_in_the_same_plan(managers) -> None:
    provider = ScriptedProvider(
        [
            action(
                ("note.create", {"title": "fresh", "content": "x"}),
                ("note.read", {"title": "fresh"}),
            )
        ]
    )
    task, final, _state, calls = run_with_spy(
        managers, provider, "Create a note called fresh and read the note fresh."
    )
    assert final.state is TaskState.COMPLETED
    assert len(calls) == 2
    assert task.plan is not None
