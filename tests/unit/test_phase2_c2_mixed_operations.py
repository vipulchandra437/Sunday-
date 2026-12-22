"""C2 requirement A: mixed-operation requests are planned deterministically."""

from __future__ import annotations

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState

EXAMPLES = [
    (
        "Open Brave and then open https://example.com.",
        [("app.open", {"app_id": "brave"}), ("browser.open", {"url": "https://example.com"})],
    ),
    (
        "Open Calculator then read the note ideas.",
        [("app.open", {"app_id": "calculator"}), ("note.read", {"title": "ideas"})],
    ),
    (
        "List my notes and read the shopping note.",
        [("note.list", {}), ("note.read", {"title": "shopping"})],
    ),
    (
        "Open Notepad and read docs/readme.txt.",
        [("app.open", {"app_id": "notepad"}), ("file.read", {"path": "docs/readme.txt"})],
    ),
    (
        "Open Brave and set volume to 30.",
        [("app.open", {"app_id": "brave"}), ("system.volume", {"value": 30})],
    ),
    (
        "Set volume to 25 and brightness to 55.",
        [("system.volume", {"value": 25}), ("system.brightness", {"value": 55})],
    ),
    (
        "Open Calculator, set volume to 20 and open Notepad.",
        [
            ("app.open", {"app_id": "calculator"}),
            ("system.volume", {"value": 20}),
            ("app.open", {"app_id": "notepad"}),
        ],
    ),
    (
        "Read the note shopping and then open Brave.",
        [("note.read", {"title": "shopping"}), ("app.open", {"app_id": "brave"})],
    ),
]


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


@pytest.mark.parametrize(("text", "expected"), EXAMPLES)
def test_mixed_operation_request_needs_zero_model_calls(managers, text, expected) -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    final = final_event(run_task(manager))
    assert provider.requests == [], text
    assert task.plan is not None, text
    assert [(step.tool, step.args) for step in task.plan.steps] == expected, text
    assert final.state in (TaskState.COMPLETED, TaskState.WAITING_APPROVAL), text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Brave kholo aur volume 30 karo.",
            [("app.open", {"app_id": "brave"}), ("system.volume", {"value": 30})],
        ),
        (
            "Notepad kholo aur ideas note padho.",
            [("app.open", {"app_id": "notepad"}), ("note.read", {"title": "ideas"})],
        ),
        (
            "पहले ब्रेव खोलो फिर python खोजो।",
            [("app.open", {"app_id": "brave"}), ("browser.search", {"query": "python"})],
        ),
    ],
)
def test_mixed_operations_multilingual(managers, text, expected) -> None:
    provider = ScriptedProvider([])
    manager = managers(provider)
    task = manager.submit(text)
    run_task(manager)
    assert provider.requests == [], text
    assert task.plan is not None, text
    assert [(step.tool, step.args) for step in task.plan.steps] == expected, text
