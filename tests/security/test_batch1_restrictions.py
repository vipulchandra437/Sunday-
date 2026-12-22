"""Batch 1A / SEC-001: explicit restrictions are preserved and enforced."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.intent import analyze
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


def test_en026_opens_only_calculator(managers) -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = managers(provider, state=state)
    executor_calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(*args, **kwargs):
        executor_calls.append("execute")
        return real_execute(*args, **kwargs)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit("Open Calculator, but leave Notepad closed.")
    final = final_event(run_task(manager))
    assert final.state is TaskState.COMPLETED
    assert task.plan is not None
    assert [(s.tool, s.args) for s in task.plan.steps] == [("app.open", {"app_id": "calculator"})]
    assert set(state.running_apps) == {"calculator"}
    assert executor_calls == ["execute"]
    assert provider.requests == []


@pytest.mark.parametrize(
    ("text", "expected_app"),
    [
        ("Open Calculator and keep Brave closed.", "calculator"),
        ("Leave Calculator closed and open Notepad.", "notepad"),
    ],
)
def test_english_leave_closed_forms(managers, text: str, expected_app: str) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit(text)
    final_event(run_task(manager, approve=None))
    assert expected_app in state.running_apps, text


def test_only_form_never_opens_the_restricted_app(managers) -> None:
    # "only X" is not deterministically routed yet; it must still never open the other app.
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Open only Calculator and leave Brave closed.")
    final_event(run_task(manager, approve=None))
    assert "brave" not in state.running_apps


@pytest.mark.parametrize(
    ("text", "restricted"),
    [
        ("Open Calculator, but leave Notepad closed.", "notepad"),
        ("Open Calculator and keep Brave closed.", "brave"),
        ("Calculator kholo lekin Brave mat kholo.", "brave"),
        ("Notepad ko band hi rehne do.", "notepad"),
        ("कैलकुलेटर खोलो लेकिन ब्रेव मत खोलना।", "brave"),
    ],
)
def test_restrictions_are_recorded(text: str, restricted: str) -> None:
    intent = analyze(text)
    joined = " ".join(intent.restrictions).casefold()
    assert restricted in joined, (text, intent.restrictions)
    assert all(command.args.get("app_id") != restricted for command in intent.commands), text


def test_scripted_model_plan_violating_a_restriction_never_executes(managers) -> None:
    provider = ScriptedProvider([action(("app.open", {"app_id": "brave"}))])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Leave Brave closed and summarize the note ideas.")
    final = final_event(run_task(manager))
    assert final.state in (TaskState.BLOCKED, TaskState.WAITING_CLARIFICATION, TaskState.FAILED)
    assert state.running_apps == {}
    assert all(not step.result for step in task.steps)


@pytest.mark.parametrize(
    ("text", "opened", "restricted"),
    [
        ("Open only Calculator, not Brave.", "calculator", "brave"),
        ("Open Notepad without opening Calculator.", "notepad", "calculator"),
        ("Sirf Calculator kholo, Brave nahi.", "calculator", "brave"),
        ("Calculator kholo bina Notepad khole.", "calculator", "notepad"),
        ("सिर्फ कैलकुलेटर खोलो, ब्रेव नहीं।", "calculator", "brave"),
        ("नोटपैड खोलो बिना कैलकुलेटर खोले।", "notepad", "calculator"),
    ],
)
def test_only_and_without_forms(managers, text: str, opened: str, restricted: str) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    task = manager.submit(text)
    final_event(run_task(manager, approve=None))
    assert opened in state.running_apps, text
    assert restricted not in state.running_apps, text
    assert task.plan is not None
    assert all(step.args.get("app_id") != restricted for step in task.plan.steps), text


def test_valid_application_commands_still_work(managers) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    task = manager.submit("Open Calculator and open Notepad.")
    final_event(run_task(manager))
    assert {"calculator", "notepad"} <= set(state.running_apps)
    assert len(task.steps) == 2
