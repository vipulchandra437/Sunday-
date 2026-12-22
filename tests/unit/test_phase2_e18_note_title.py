"""E18: a note title must be user-provided, never invented from note content."""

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
    {"schema_version": 1, "kind": "clarification", "message": "What title?", "steps": []}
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
    ("text", "invented"),
    [
        ("Write a note saying open Brave and Calculator.", "open Brave"),
        ("Write a note saying buy milk tomorrow.", "milk"),
        ("Create a note containing restart my computer.", "restart"),
        ("Note likho jismen open Brave and Calculator.", "Brave"),
    ],
)
def test_invented_note_title_is_rejected_without_execution(managers, text, invented) -> None:
    provider = ScriptedProvider(
        [action(("note.create", {"title": invented, "content": "x"})), CLARIFY]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    final = final_event(run_task(manager, approve=None))
    # Missing title: always clarification, never a silent block or completion.
    assert final.state is TaskState.WAITING_CLARIFICATION, text
    assert state.notes == {"shopping": state.notes["shopping"], "ideas": state.notes["ideas"]}
    assert all(not step.result for step in task.steps), text


@pytest.mark.parametrize(
    ("text", "title"),
    [
        ("Create a note titled Shopping with content buy milk.", "Shopping"),
        ("Create a note titled Ideas containing learn Python.", "Ideas"),
    ],
)
def test_explicit_note_title_is_accepted(managers, text, title) -> None:
    provider = ScriptedProvider([action(("note.create", {"title": title, "content": "x"}))])
    state = SimulationState()
    manager = managers(provider, state=state)
    manager.submit(text)
    final = final_event(run_task(manager))
    assert final.state is TaskState.COMPLETED, text
    assert title in state.notes


def test_clause_scoped_title_blocks_unrelated_clause_contamination() -> None:
    from sunday.core.registry import build_default_registry
    from sunday.core.schemas import ActionPlan, ActionStep
    from sunday.core.semantic_validator import validate_plan

    registry = build_default_registry()
    for text, title in (
        ("Open Brave and create a note saying buy milk.", "Brave"),
        ("Brave kholo aur note likho jismen buy milk.", "Brave"),
        ("Open Notepad and write a note containing learn Python.", "Notepad"),
    ):
        plan = ActionPlan(
            plan_id="p",
            steps=[
                ActionStep(
                    action_id="a1", tool="note.create", args={"title": title, "content": "x"}
                )
            ],
        )
        result = validate_plan(plan, text, registry)
        assert result.ok is False, (text, title)
        # Rejected either as an ungrounded title or as an unrequested action; never authorized.
        assert result.ok is False, (text, title)


@pytest.mark.parametrize(
    "text",
    [
        "Create a note titled Groceries.",
        "Create a note titled 'Groceries'.",
        "Groceries note banao.",
    ],
)
def test_explicit_title_forms_are_accepted(text: str) -> None:
    from sunday.core.registry import build_default_registry
    from sunday.core.schemas import ActionPlan, ActionStep
    from sunday.core.semantic_validator import validate_plan

    plan = ActionPlan(
        plan_id="p",
        steps=[
            ActionStep(
                action_id="a1", tool="note.create", args={"title": "Groceries", "content": ""}
            )
        ],
    )
    assert validate_plan(plan, text, build_default_registry()).ok is True, text


def test_clarification_follow_up_supplies_the_title(managers) -> None:
    provider = ScriptedProvider(
        [action(("note.create", {"title": "invented", "content": "x"})), CLARIFY]
    )
    manager = managers(provider)
    manager.submit("Write a note saying buy milk tomorrow.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    follow_up = manager.submit("Groceries")
    final_event(run_task(manager))
    assert follow_up.plan is not None
    assert follow_up.plan.steps[0].tool == "note.create"
    assert follow_up.plan.steps[0].args["title"] == "Groceries"
