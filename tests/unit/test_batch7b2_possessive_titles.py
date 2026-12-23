"""Batch 7B-2B: possessive wording never becomes a note title."""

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


def run(managers, provider, text, state=None):
    state = state or SimulationState()
    manager = managers(provider, state=state)
    calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(*args, **kwargs):
        calls.append(args[0].tool)
        return real_execute(*args, **kwargs)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    final = final_event(run_task(manager, approve=None))
    return task, final, state, calls


@pytest.mark.parametrize(
    "text",
    [
        "Read my note shopping and read my note ideas.",
        "Mera note shopping padho aur mera note ideas padho.",
    ],
)
def test_two_possessive_note_reads_execute_twice(managers, text: str) -> None:
    provider = ScriptedProvider(
        [
            action(
                ("note.read", {"title": "shopping"}),
                ("note.read", {"title": "ideas"}),
            )
        ]
    )
    task, final, _state, calls = run(managers, provider, text)
    assert final.state.value == "completed", text
    assert calls == ["note.read", "note.read"], text
    assert task.plan is not None
    assert [s.args["title"] for s in task.plan.steps] == ["shopping", "ideas"]


def test_single_possessive_note_read_executes(managers) -> None:
    _task, final, _state, calls = run(
        managers,
        ScriptedProvider([action(("note.read", {"title": "shopping"}))]),
        "Read my note shopping.",
    )
    assert final.state.value == "completed"
    assert calls == ["note.read"]


@pytest.mark.parametrize("text", ["Read my note.", "मेरा नोट पढ़ो।", "Mera note padho."])
def test_possessive_alone_is_not_a_title(managers, text: str) -> None:
    _task, _final, state, calls = run(
        managers, ScriptedProvider([action(("note.read", {"title": "my"}))]), text
    )
    assert calls == [], text
    assert state.snapshot()["notes"] == ["ideas", "shopping"], text


def test_explicit_named_generic_title_reads_once_when_present(managers) -> None:
    from sunday.tools.base import Note

    state = SimulationState()
    state.notes["My Note"] = Note("My Note", "synthetic fixture content")
    _task, final, _state, calls = run(
        managers,
        ScriptedProvider([action(("note.read", {"title": "My Note"}))]),
        'Read the note titled "My Note".',
        state=state,
    )
    assert final.state.value == "completed"
    assert calls == ["note.read"]


def test_explicit_named_generic_title_absent_fails_safely(managers) -> None:
    _task, final, _state, calls = run(
        managers,
        ScriptedProvider([action(("note.read", {"title": "My Note"}))]),
        'Read the note titled "My Note".',
    )
    assert calls == []
    assert final.state.value in ("failed", "waiting_clarification", "blocked")


def test_literal_content_and_restrictions_remain_protected() -> None:
    from sunday.core.intent import analyze

    literal = analyze("Write a note saying read my note shopping.")
    assert [c.tool for c in literal.commands if c.tool == "note.read"] == []
    restricted = analyze("Do not open Brave.")
    assert restricted.commands == []
    assert restricted.restrictions
