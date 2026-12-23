"""Batch 7A: model-path probes for wrong target and wrong ordering."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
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


def test_wrong_target_on_the_model_path_is_rejected(managers) -> None:
    provider = ScriptedProvider([action(("app.open", {"app_id": "notepad"}))])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Open Calculator and summarize my notes.")
    final = final_event(run_task(manager))
    assert final is not None
    assert "notepad" not in state.running_apps
    assert "calculator" not in state.running_apps
    assert all(not step.result for step in task.steps)


def test_wrong_order_on_the_model_path_is_rejected(managers) -> None:
    # Requested order: create the note first, then open Calculator. The plan reverses it.
    provider = ScriptedProvider(
        [
            action(
                ("app.open", {"app_id": "calculator"}),
                ("note.create", {"title": "standup", "content": ""}),
            )
        ]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Create a note called standup and then open Calculator.")
    final = final_event(run_task(manager))
    assert final is not None
    assert state.running_apps == {}
    assert "standup" not in state.notes
    assert all(not step.result for step in task.steps)


def test_correct_order_on_the_model_path_executes() -> None:
    state = SimulationState()
    provider = ScriptedProvider(
        [
            action(
                ("note.create", {"title": "standup", "content": ""}),
                ("app.open", {"app_id": "calculator"}),
            )
        ]
    )
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    try:
        manager.submit("Create a note called standup and then open Calculator.")
        run_task(manager)
    finally:
        manager.close()
    assert "standup" in state.notes
    assert "calculator" in state.running_apps
