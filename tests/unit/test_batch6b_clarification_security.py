"""Batch 6B: clarification is bound to its operation and cannot be hijacked."""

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
    {"schema_version": 1, "kind": "clarification", "message": "Which one?", "steps": []}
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


@pytest.mark.parametrize("path", ["docs/Brave.txt", "docs/Calculator.txt", "docs/Notepad.txt"])
def test_file_clarification_never_opens_an_app(managers, path: str) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Open the file.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    follow_up = manager.submit(path)
    run_task(manager)
    assert state.running_apps == {}
    assert follow_up.plan is not None
    assert [step.tool for step in follow_up.plan.steps] == ["file.read"]
    assert follow_up.plan.steps[0].args["path"] == path


def test_genuine_app_clarification_still_works(managers) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Open it.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    follow_up = manager.submit("Calculator.")
    run_task(manager)
    assert "calculator" in state.running_apps
    assert follow_up.plan.steps[0].tool == "app.open"


@pytest.mark.parametrize("unrelated", ["What time is it?", "How are you?", "Open Calculator."])
def test_unrelated_answer_is_not_used_as_a_note_title(managers, unrelated: str) -> None:
    state = SimulationState()
    provider = ScriptedProvider(
        [action(("note.create", {"title": "Buy milk", "content": "buy milk"})), CLARIFY]
    )
    manager = managers(provider, state=state)
    manager.submit("Write a note saying buy milk.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    before = dict(state.notes)
    manager.submit(unrelated)
    run_task(manager)
    assert state.notes == before


def test_explicit_title_completes_the_note_with_its_content(managers) -> None:
    provider = ScriptedProvider(
        [action(("note.create", {"title": "Buy milk", "content": "buy milk"})), CLARIFY]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    manager.submit("Write a note saying buy milk.")
    final_event(run_task(manager))
    follow_up = manager.submit("Shopping")
    run_task(manager)
    assert follow_up.plan is not None
    assert follow_up.plan.steps[0].tool == "note.create"
    assert follow_up.plan.steps[0].args["title"] == "Shopping"
    assert "buy milk" in str(follow_up.plan.steps[0].args.get("content", ""))
