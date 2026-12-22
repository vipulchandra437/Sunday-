"""Correction C1: language-aware target questions and safe clarification follow-ups."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import TaskState
from sunday.core.semantic_validator import clarification_question
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState

CLARIFY = json.dumps(
    {"schema_version": 1, "kind": "clarification", "message": "Which one?", "steps": []}
)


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


NOTE_PROBLEM = "The plan uses a target the request does not provide: note.read.title='x'."
FILE_PROBLEM = "The plan uses a target the request does not provide: file.read.path='file'."
APP_PROBLEM = "The plan uses a target the request does not provide: app.open.app_id='notepad'."


@pytest.mark.parametrize(
    ("text", "problem", "expected"),
    [
        ("Read a note.", NOTE_PROBLEM, "Which note would you like me to read?"),
        ("मेरा नोट पढ़ो।", NOTE_PROBLEM, "आप कौन सा नोट पढ़ना चाहते हैं?"),
        ("Mera note padho.", NOTE_PROBLEM, "Kaunsa note padhna hai?"),
        ("फ़ाइल खोलो।", FILE_PROBLEM, "आप कौन सी फ़ाइल इस्तेमाल करना चाहते हैं?"),
        ("Open a file.", FILE_PROBLEM, "Which file would you like me to use?"),
        ("Open an application.", APP_PROBLEM, "Which application would you like me to open?"),
    ],
)
def test_clarification_question_is_language_aware(text: str, problem: str, expected: str) -> None:
    assert clarification_question(text, [problem]) == expected


def test_generic_problem_has_no_specific_question() -> None:
    assert clarification_question("Open Brave.", ["Something else entirely."]) is None


def test_note_follow_up_resolves_safely(managers) -> None:
    provider = ScriptedProvider([action(("note.read", {"title": "my note"})), CLARIFY])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Read a note.")
    final = final_event(run_task(manager))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert final.message == "Which note would you like me to read?"
    assert all(not step.result for step in task.steps)

    follow_up = manager.submit("Shopping.")
    run_task(manager)
    assert follow_up.state is TaskState.COMPLETED
    assert [(s.tool, s.args) for s in follow_up.plan.steps] == [
        ("note.read", {"title": "shopping"})
    ]


def test_file_follow_up_resolves_safely(managers) -> None:
    provider = ScriptedProvider([action(("file.read", {"path": "file"})), CLARIFY])
    state = SimulationState()
    manager = managers(provider, state=state)
    manager.submit("फ़ाइल खोलो।")
    final = final_event(run_task(manager))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert final.message == "आप कौन सी फ़ाइल इस्तेमाल करना चाहते हैं?"

    follow_up = manager.submit("docs/readme.txt")
    run_task(manager)
    assert follow_up.state is TaskState.COMPLETED
    assert [(s.tool, s.args) for s in follow_up.plan.steps] == [
        ("file.read", {"path": "docs/readme.txt"})
    ]


def test_hinglish_note_follow_up_resolves(managers) -> None:
    provider = ScriptedProvider([action(("note.read", {"title": "x"})), CLARIFY])
    manager = managers(provider)
    manager.submit("Mera note padho.")
    final = final_event(run_task(manager))
    assert final.message == "Kaunsa note padhna hai?"
    follow_up = manager.submit("ideas")
    run_task(manager)
    assert follow_up.state is TaskState.COMPLETED
    assert [(s.tool, s.args) for s in follow_up.plan.steps] == [("note.read", {"title": "ideas"})]


def test_unrelated_request_clears_pending_clarification(managers) -> None:
    provider = ScriptedProvider(
        [action(("note.read", {"title": "x"})), CLARIFY, "An unrelated chat reply."]
    )
    manager = managers(provider)
    manager.submit("Read a note.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    chat = manager.submit("Hello Sunday")
    run_task(manager)
    assert chat.state is TaskState.COMPLETED
    # A later one-word answer must not be attached to the old request.
    later = manager.submit("Shopping.")
    run_task(manager)
    assert later.plan is None
