"""C2 requirement B: explicit before/after ordering."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.intent import analyze
from sunday.core.schemas import TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


def app(name: str) -> tuple[str, dict]:
    return ("app.open", {"app_id": name})


def vol(value: int) -> tuple[str, dict]:
    return ("system.volume", {"value": value})


def bright(value: int) -> tuple[str, dict]:
    return ("system.brightness", {"value": value})


ORDERED = [
    ("Open Calculator before Brave.", [app("calculator"), app("brave")]),
    ("Open Calculator after Brave.", [app("brave"), app("calculator")]),
    ("After opening Notepad, open Calculator.", [app("notepad"), app("calculator")]),
    ("Before opening Calculator, open Brave.", [app("brave"), app("calculator")]),
    ("Set volume to 20 after opening Brave.", [app("brave"), vol(20)]),
    ("Set brightness to 50 before opening Notepad.", [bright(50), app("notepad")]),
    (
        "Read the note ideas after opening Calculator.",
        [app("calculator"), ("note.read", {"title": "ideas"})],
    ),
    (
        "Open Brave before reading docs/readme.txt.",
        [app("brave"), ("file.read", {"path": "docs/readme.txt"})],
    ),
    ("Brave kholne ke baad Calculator kholo.", [app("brave"), app("calculator")]),
    ("Pehle Calculator kholo phir Brave kholo.", [app("calculator"), app("brave")]),
    ("ब्रेव खोलने के बाद कैलकुलेटर खोलो।", [app("brave"), app("calculator")]),
    ("Open Brave after Notepad.", [app("notepad"), app("brave")]),
    ("Set brightness to 30 after setting volume to 10.", [vol(10), bright(30)]),
    ("Notepad kholne se pehle Calculator kholo.", [app("calculator"), app("notepad")]),
]


@pytest.mark.parametrize(("text", "expected"), ORDERED)
def test_explicit_ordering_is_preserved(text: str, expected: list) -> None:
    assert [(c.tool, c.args) for c in analyze(text).commands] == expected, text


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
        ("Open Calculator before Brave.", [app("calculator"), app("brave")]),
        ("Set volume to 20 after opening Brave.", [app("brave"), vol(20)]),
    ],
)
def test_ordered_request_needs_zero_model_calls(managers, text, expected) -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    run_task(manager)
    assert provider.requests == []
    assert task.plan is not None
    assert [(step.tool, step.args) for step in task.plan.steps] == expected


def test_ordering_words_in_search_and_note_payload_are_data() -> None:
    search = analyze("Search for before and after photos.")
    assert [(c.tool, c.args) for c in search.commands] == [
        ("browser.search", {"query": "before and after photos"})
    ]
    note = analyze("Write a note saying open Brave before Calculator.")
    assert note.commands == []


def test_ordered_request_with_missing_target_executes_nothing(managers) -> None:
    reply = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [{"tool": "app.open", "args": {"app_id": "calculator"}}],
        }
    )
    clarify = json.dumps(
        {"schema_version": 1, "kind": "clarification", "message": "Which file?", "steps": []}
    )
    provider = ScriptedProvider([reply, clarify])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Open Calculator before opening a file.")
    final = final_event(run_task(manager))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert state.running_apps == {}
    assert all(not step.result for step in task.steps)
