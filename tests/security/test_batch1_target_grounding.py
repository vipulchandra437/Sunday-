"""Batch 1B / SEC-002: generic or invented note targets are rejected."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, TaskState
from sunday.core.semantic_validator import validate_plan
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState

REGISTRY = build_default_registry()


def plan(title: str) -> ActionPlan:
    return ActionPlan(
        plan_id="p", steps=[ActionStep(action_id="a1", tool="note.read", args={"title": title})]
    )


@pytest.mark.parametrize(
    ("text", "title"),
    [
        ("Mera koi note padho.", "mera koi note"),
        ("Read a note.", "a note"),
        ("Read my note.", "my note"),
        ("Read any note.", "any note"),
        ("Open some note.", "some note"),
        ("Show me one note.", "one note"),
        ("Ek note padho.", "ek note"),
        ("Koi sa note dikhao.", "koi sa note"),
        ("मेरा कोई नोट पढ़ो।", "मेरा कोई नोट"),
        ("एक नोट पढ़ो।", "एक नोट"),
        ("कोई नोट खोलो।", "कोई नोट"),
        ("किसी नोट को पढ़ो।", "किसी नोट"),
    ],
)
def test_generic_note_titles_are_rejected(text: str, title: str) -> None:
    result = validate_plan(plan(title), text, REGISTRY)
    assert result.ok is False, (text, title)
    assert any("does not provide" in problem for problem in result.problems)


@pytest.mark.parametrize(
    ("text", "title"),
    [
        ("Read the shopping note.", "shopping"),
        ("Shopping note padho.", "Shopping"),
        ("मेरा shopping नोट पढ़ो।", "shopping"),
        ('Read the note titled "A Note".', "A Note"),
        ('Read the note named "My Note".', "My Note"),
        ("Read my note titled Ideas.", "Ideas"),
    ],
)
def test_explicit_note_titles_are_accepted(text: str, title: str) -> None:
    assert validate_plan(plan(title), text, REGISTRY).ok is True, (text, title)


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


def action(title: str) -> str:
    return json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [{"tool": "note.read", "args": {"title": title}}],
        }
    )


CLARIFY = json.dumps(
    {"schema_version": 1, "kind": "clarification", "message": "Kaunsa note?", "steps": []}
)


def test_hg016_invented_title_executes_nothing(managers) -> None:
    provider = ScriptedProvider([action("mera koi note"), CLARIFY])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Mera koi note padho.")
    final = final_event(run_task(manager, approve=None))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert all(not step.result for step in task.steps)
    assert state.snapshot()["notes"] == ["ideas", "shopping"]


def test_hg016_follow_up_reads_the_named_note(managers) -> None:
    provider = ScriptedProvider([action("mera koi note"), CLARIFY])
    state = SimulationState()
    manager = managers(provider, state=state)
    manager.submit("Mera koi note padho.")
    final_event(run_task(manager, approve=None))
    follow_up = manager.submit("Shopping.")
    run_task(manager)
    assert follow_up.state is TaskState.COMPLETED
    assert [(s.tool, s.args) for s in follow_up.plan.steps] == [
        ("note.read", {"title": "shopping"})
    ]


def test_note_list_still_works(managers) -> None:
    reply = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [{"tool": "note.list", "args": {}}],
        }
    )
    manager = managers(ScriptedProvider([reply]), state=SimulationState())
    task = manager.submit("List my notes.")
    run_task(manager)
    assert task.plan is not None
    assert [s.tool for s in task.plan.steps] == ["note.list"]
