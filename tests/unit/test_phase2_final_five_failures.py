"""Final five-failure corrections: H09, H11, G10 and G18 through the task manager."""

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
    {"schema_version": 1, "kind": "clarification", "message": "Which note?", "steps": []}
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
    ("text", "expected"),
    [
        (
            "ब्रेव खोलो और फिर https://docs.example.com खोलो।",
            [
                ("app.open", {"app_id": "brave"}),
                ("browser.open", {"url": "https://docs.example.com"}),
            ],
        ),
        (
            "सभी नोट दिखाओ और shopping नोट पढ़ो।",
            [("note.list", {}), ("note.read", {"title": "shopping"})],
        ),
        (
            "shopping note padho aur file docs/notes.md padho.",
            [("note.read", {"title": "shopping"}), ("file.read", {"path": "docs/notes.md"})],
        ),
        (
            "ideas नोट पढ़ो और ब्रेव खोलो।",
            [("note.read", {"title": "ideas"}), ("app.open", {"app_id": "brave"})],
        ),
    ],
)
def test_complete_deterministic_plans_execute_and_verify(managers, text, expected) -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    final = final_event(run_task(manager))
    assert provider.requests == [], text
    assert [(step.tool, step.args) for step in task.plan.steps] == expected, text
    assert final.state is TaskState.COMPLETED, text
    assert all(step.status.value == "verified" for step in task.steps), text


def test_g18_embedded_actions_never_reach_the_executor(managers) -> None:
    # A scripted planner that (incorrectly) proposes the embedded actions must not execute.
    provider = ScriptedProvider(
        [
            action(("app.open", {"app_id": "brave"}), ("app.open", {"app_id": "calculator"})),
            CLARIFY,
        ]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Note likho jismen open Brave and Calculator.")
    final = final_event(run_task(manager))
    assert state.running_apps == {}
    assert all(not step.result for step in task.steps)
    assert final.state is not TaskState.COMPLETED


def test_missing_note_target_asks_without_partial_execution(managers) -> None:
    provider = ScriptedProvider([action(("note.read", {"title": "x"})), CLARIFY])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("सभी नोट दिखाओ और नोट पढ़ो।")
    final = final_event(run_task(manager))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert state.snapshot()["notes"] == ["ideas", "shopping"]
    assert all(not step.result for step in task.steps)
