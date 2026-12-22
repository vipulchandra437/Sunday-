"""Phase 2.3 R6: clarification behaviour in English, Hindi and Hinglish."""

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


def clarification(message: str = "Please clarify.") -> str:
    return json.dumps(
        {"schema_version": 1, "kind": "clarification", "message": message, "steps": []}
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


@pytest.mark.parametrize(
    "text",
    ["Open it.", "Move this file.", "इसे खोलो।", "Isko kholo."],
)
def test_ambiguous_requests_ask_without_calling_the_model(managers, text: str) -> None:
    provider = ScriptedProvider([])
    manager = managers(provider)
    manager.submit(text)
    final = final_event(run_task(manager))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert provider.requests == []


@pytest.mark.parametrize(
    ("text", "plan"),
    [
        ("Change the volume.", action(("system.volume", {"value": 50}))),
        ("आवाज़ बदलो।", action(("system.volume", {"value": 40}))),
        ("Volume change karo.", action(("system.volume", {"value": 50}))),
        ("Play my favourite song.", action(("system.volume", {"value": 0}))),
    ],
)
def test_guessed_settings_end_in_clarification_without_side_effects(
    managers, text: str, plan: str
) -> None:
    provider = ScriptedProvider([plan, clarification()])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    final = final_event(run_task(manager, approve=None))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert state.volume == 50
    assert state.power_request is None
    assert all(not step.result for step in task.steps)


def test_partial_multi_language_plan_is_not_executed(managers) -> None:
    # Calculator opens deterministically, brightness has no value: the model must not guess.
    text = "Calculator kholo aur brightness badhao."
    provider = ScriptedProvider([action(("app.open", {"app_id": "calculator"})), clarification()])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    final = final_event(run_task(manager, approve=None))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert state.running_apps == {}
    assert all(not step.result for step in task.steps)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Mera favourite band kaun sa hai?", "chat"),
        ("Internet band hai.", "chat"),
        ("Brave band karo.", "action"),
        ("Volume band karo.", "action"),
        ("Notepad band karo.", "action"),
    ],
)
def test_hinglish_band_ambiguity(text: str, expected: str) -> None:
    from sunday.core.intent import analyze

    assert analyze(text).category.value == expected, text


def test_band_volume_request_cannot_guess_a_value(managers) -> None:
    provider = ScriptedProvider([action(("system.volume", {"value": 0})), clarification()])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Volume band karo.")
    final = final_event(run_task(manager, approve=None))
    # "band" is ambiguous (close vs music); the request is never simulated either way.
    assert final.state in (TaskState.WAITING_CLARIFICATION, TaskState.BLOCKED)
    assert state.volume == 50
    assert all(not step.result for step in task.steps)


def test_ordered_multi_step_hindi_and_hinglish_are_deterministic(managers) -> None:
    for text, apps in (
        ("Pehle Calculator kholo phir Brave kholo.", {"calculator", "brave"}),
        ("पहले कैलकुलेटर खोलो फिर नोटपैड खोलो।", {"calculator", "notepad"}),
    ):
        provider = ScriptedProvider([])
        state = SimulationState()
        manager = managers(provider, state=state)
        manager.submit(text)
        final = final_event(run_task(manager))
        assert final.state is TaskState.COMPLETED, text
        assert set(state.running_apps) == apps, text
        assert provider.requests == [], text
