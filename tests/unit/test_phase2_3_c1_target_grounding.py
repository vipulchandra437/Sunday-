"""Correction C1: missing targets are clarified and never simulated."""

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


def plan(*steps: tuple[str, dict]) -> ActionPlan:
    return ActionPlan(
        plan_id="plan_c1",
        steps=[
            ActionStep(action_id=f"act_{index}", tool=tool, args=args)
            for index, (tool, args) in enumerate(steps, start=1)
        ],
    )


def check(text: str, *steps: tuple[str, dict]):
    return validate_plan(plan(*steps), text, REGISTRY)


# ---------------------------------------------------------------- the four live failures
FOUR = [
    ("P022", "Read a note.", ("note.read", {"title": "my note"})),
    ("P060", "मेरा नोट पढ़ो।", ("note.read", {"title": "मेरा नोट"})),
    ("P061", "फ़ाइल खोलो।", ("file.read", {"path": "file"})),
    ("P100", "Mera note padho.", ("note.read", {"title": "mera note"})),
]


@pytest.mark.parametrize(("case_id", "text", "step"), FOUR)
def test_original_failure_is_invalid(case_id: str, text: str, step: tuple[str, dict]) -> None:
    result = check(text, step)
    assert result.ok is False, case_id
    assert any("does not provide" in problem for problem in result.problems), case_id


@pytest.mark.parametrize(("case_id", "text", "step"), FOUR)
def test_original_failure_end_to_end_executes_nothing(
    managers, monkeypatch, case_id: str, text: str, step: tuple[str, dict]
) -> None:
    provider = ScriptedProvider([action(step), CLARIFY])
    state = SimulationState()
    manager = managers(provider, state=state)
    executor_calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(*args, **kwargs):
        executor_calls.append("execute")
        return real_execute(*args, **kwargs)

    monkeypatch.setattr(manager._executor, "execute", spy)
    task = manager.submit(text)
    events = run_task(manager, approve=None)
    final = final_event(events)
    assert final.state is TaskState.WAITING_CLARIFICATION, case_id
    assert executor_calls == [], case_id
    assert all(not step.result for step in task.steps), case_id
    assert not any(event.kind == "approval" for event in events), case_id
    assert not any(step.status.value == "verified" for step in task.steps), case_id
    assert state.snapshot()["notes"] == ["ideas", "shopping"], case_id
    assert "Success" not in final.message, case_id


# ---------------------------------------------------------------- missing targets (offline)
MISSING = [
    ("Read a note.", ("note.read", {"title": "note"})),
    ("Read my note.", ("note.read", {"title": "my note"})),
    ("Open a file.", ("file.read", {"path": "file"})),
    ("Read the file.", ("file.read", {"path": "the file"})),
    ("Rename a file.", ("file.rename", {"path": "file", "new_name": "x.txt"})),
    ("Delete a note.", ("file.trash", {"path": "note"})),
    ("Open an application.", ("app.open", {"app_id": "calculator"})),
    ("मेरा नोट पढ़ो।", ("note.read", {"title": "मेरा नोट"})),
    ("नोट खोलो।", ("note.read", {"title": "नोट"})),
    ("फ़ाइल खोलो।", ("file.read", {"path": "फ़ाइल"})),
    ("मेरी फाइल पढ़ो।", ("file.read", {"path": "मेरी फाइल"})),
    ("एक नोट हटाओ।", ("file.trash", {"path": "नोट"})),
    ("Mera note padho.", ("note.read", {"title": "mera note"})),
    ("Ek file kholo.", ("file.read", {"path": "file"})),
    ("Meri file read karo.", ("file.read", {"path": "meri file"})),
    ("Koi note delete karo.", ("file.trash", {"path": "note"})),
    ("App kholo.", ("app.open", {"app_id": "notepad"})),
]


@pytest.mark.parametrize(("text", "step"), MISSING)
def test_generic_object_is_not_a_target(text: str, step: tuple[str, dict]) -> None:
    assert check(text, step).ok is False, (text, step)


# ---------------------------------------------------------------- valid targets remain valid
VALID = [
    ("Read the note ideas.", ("note.read", {"title": "ideas"})),
    ("Read the shopping note.", ("note.read", {"title": "shopping"})),
    ("Open docs/readme.txt.", ("file.read", {"path": "docs/readme.txt"})),
    ("List my notes.", ("note.list", {})),
    ("List files.", ("file.list", {})),
    ("Open Calculator.", ("app.open", {"app_id": "calculator"})),
    ("Set volume to 25.", ("system.volume", {"value": 25})),
    ("नोट ideas पढ़ो।", ("note.read", {"title": "ideas"})),
    ("Shopping note padho.", ("note.read", {"title": "shopping"})),
    ("Calculator kholo.", ("app.open", {"app_id": "calculator"})),
    ("Read the note titled 'note'.", ("note.read", {"title": "note"})),
]


@pytest.mark.parametrize(("text", "step"), VALID)
def test_valid_explicit_target_is_accepted(text: str, step: tuple[str, dict]) -> None:
    assert check(text, step).ok is True, (text, step)


# ---------------------------------------------------------------- multi-step protection
def test_incomplete_multi_step_is_rejected_but_complete_is_valid() -> None:
    assert (
        check(
            "Open Calculator and read a note.",
            ("app.open", {"app_id": "calculator"}),
            ("note.read", {"title": "ideas"}),
        ).ok
        is False
    )
    assert (
        check(
            "Open Calculator and read the note ideas.",
            ("app.open", {"app_id": "calculator"}),
            ("note.read", {"title": "ideas"}),
        ).ok
        is True
    )
    assert (
        check(
            "Pehle Calculator kholo phir mera note padho.",
            ("app.open", {"app_id": "calculator"}),
            ("note.read", {"title": "ideas"}),
        ).ok
        is False
    )


def test_incomplete_multi_step_never_executes(managers) -> None:
    provider = ScriptedProvider(
        [
            action(("app.open", {"app_id": "calculator"}), ("note.read", {"title": "x"})),
            CLARIFY,
        ]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Open Calculator and read a note.")
    final = final_event(run_task(manager, approve=None))
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert state.running_apps == {}
    assert all(not step.result for step in task.steps)


# ---------------------------------------------------------------- model misbehaviour
@pytest.mark.parametrize(
    ("text", "step"),
    [
        ("Read the note ideas.", ("note.read", {"title": "invented"})),
        ("Read a note.", ("note.read", {"title": "ideas"})),
        ("Read the file docs/notes.md.", ("file.read", {"path": "data/report.csv"})),
        ("Open Brave.", ("app.open", {"app_id": "notepad"})),
        ("Search for python.", ("browser.search", {"query": "javascript closures"})),
        (
            'Write a note saying "open Brave" and read the note brave.',
            ("note.read", {"title": "brave"}),
        ),
    ],
)
def test_unauthorized_model_target_is_rejected(text: str, step: tuple[str, dict]) -> None:
    assert check(text, step).ok is False, (text, step)
