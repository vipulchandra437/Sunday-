"""Phase 2.3: multi-step completeness, bounded semantic repair and no partial execution."""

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


def plan(*steps: tuple[str, dict]) -> ActionPlan:
    return ActionPlan(
        plan_id="plan_p23",
        steps=[
            ActionStep(action_id=f"act_{index}", tool=tool, args=args)
            for index, (tool, args) in enumerate(steps, start=1)
        ],
    )


def semantic(text: str, *steps: tuple[str, dict]):
    return validate_plan(plan(*steps), text, REGISTRY)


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


MULTI_STEP = [
    (
        "Open Brave and then open https://example.com.",
        [("app.open", {"app_id": "brave"})],
        [("app.open", {"app_id": "brave"}), ("browser.open", {"url": "https://example.com"})],
    ),
    (
        "Open Calculator then read the note ideas.",
        [("app.open", {"app_id": "calculator"})],
        [("app.open", {"app_id": "calculator"}), ("note.read", {"title": "ideas"})],
    ),
    (
        "Set volume to 25 and brightness to 55.",
        [("system.volume", {"value": 25})],
        [("system.volume", {"value": 25}), ("system.brightness", {"value": 55})],
    ),
    (
        "Open the note shopping and then read the file docs/notes.md.",
        [("note.read", {"title": "shopping"})],
        [("note.read", {"title": "shopping"}), ("file.read", {"path": "docs/notes.md"})],
    ),
    (
        "Rename the file docs/readme.txt to notes.txt and delete data/report.csv.",
        [("file.rename", {"path": "docs/readme.txt", "new_name": "notes.txt"})],
        [
            ("file.rename", {"path": "docs/readme.txt", "new_name": "notes.txt"}),
            ("file.trash", {"path": "data/report.csv"}),
        ],
    ),
]


@pytest.mark.parametrize(("text", "partial", "complete"), MULTI_STEP)
def test_partial_multi_step_plan_is_incomplete(text, partial, complete) -> None:
    result = semantic(text, *partial)
    assert result.ok is False
    assert result.outcome.value == "incomplete"
    assert any("missing a requested action" in problem for problem in result.problems)
    assert semantic(text, *complete).ok is True


def test_partial_plan_never_executes(managers) -> None:
    # A repair that stays incomplete must never simulate the understood portion.
    text = "Create a note called standup and read the note ideas."
    provider = ScriptedProvider(
        [
            action(("note.create", {"title": "standup", "content": ""})),
            action(("note.create", {"title": "standup", "content": ""})),
        ]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    events = run_task(manager, approve=None)
    final = final_event(events)
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert all(not step.result for step in task.steps)
    assert state.snapshot()["volume"] == 50
    assert state.running_apps == {}


def test_bounded_repair_fixes_incomplete_plan(managers) -> None:
    text = "Create a note called standup and read the note ideas."
    provider = ScriptedProvider(
        [
            action(("note.create", {"title": "standup", "content": ""})),
            action(
                ("note.create", {"title": "standup", "content": ""}),
                ("note.read", {"title": "ideas"}),
            ),
        ]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    manager.submit(text)
    events = run_task(manager)
    assert final_event(events).state is TaskState.COMPLETED
    assert len(provider.requests) == 2
    repair_prompt = "\n".join(message.content for message in provider.requests[1].messages)
    assert "rejected by validation" in repair_prompt
    assert "missing a requested action" in repair_prompt


def test_repair_is_bounded_and_falls_back_to_clarification(managers) -> None:
    text = "Create a note called standup and read the note ideas."
    provider = ScriptedProvider(
        [
            action(("note.create", {"title": "standup", "content": ""})),
            action(("note.create", {"title": "standup", "content": ""})),
        ]
    )
    manager = managers(provider)
    manager.submit(text)
    events = run_task(manager)
    assert final_event(events).state is TaskState.WAITING_CLARIFICATION
    assert len(provider.requests) == 2


def test_no_repair_for_prohibited_plan(managers) -> None:
    provider = ScriptedProvider([action(("file.trash", {"path": "docs/notes.md"}))])
    manager = managers(provider)
    manager.submit("List files in docs.")
    events = run_task(manager)
    assert final_event(events).state is TaskState.BLOCKED
    assert len(provider.requests) == 1


def test_repair_does_not_run_after_planner_schema_repair(managers) -> None:
    provider = ScriptedProvider(
        [
            "not json",
            action(("note.read", {"title": "ideas"})),
        ]
    )
    manager = managers(provider)
    manager.submit("Create a note called standup and read the note ideas.")
    run_task(manager)
    assert len(provider.requests) == 2  # schema repair already used the second call


def test_quoted_and_compound_text_does_not_create_requirements() -> None:
    assert (
        semantic(
            "Write a note titled Brave saying 'open Brave and Calculator'.",
            ("note.create", {"title": "Brave", "content": "open Brave and Calculator"}),
        ).ok
        is True
    )
    assert semantic("Search for cats and dogs.", ("browser.search", {"query": "cats and dogs"})).ok
    assert (
        semantic(
            "Create a note titled 'Books and Movies'.",
            ("note.create", {"title": "Books and Movies", "content": ""}),
        ).ok
        is True
    )
    assert (
        semantic(
            "Do not open Brave, just open Calculator.",
            ("app.open", {"app_id": "calculator"}),
        ).ok
        is True
    )


def test_repeated_requested_actions_are_supported() -> None:
    assert (
        semantic(
            "Open Brave and Calculator.",
            ("app.open", {"app_id": "brave"}),
            ("app.open", {"app_id": "calculator"}),
        ).ok
        is True
    )
    assert (
        semantic(
            "Open Brave and Calculator.",
            ("app.open", {"app_id": "brave"}),
        ).ok
        is False
    )


def test_missing_numeric_value_is_never_guessed(managers) -> None:
    for text in ("Change the volume.", "Volume change karo.", "Set the volume to loud."):
        result = semantic(text, ("system.volume", {"value": 50}))
        assert result.ok is False, text
        assert any("does not state a volume value" in problem for problem in result.problems)
    assert semantic("Set the volume to 20.", ("system.volume", {"value": 20})).ok is True
    provider = ScriptedProvider(
        [
            action(("system.volume", {"value": 50})),
            json.dumps(
                {
                    "schema_version": 1,
                    "kind": "clarification",
                    "message": "Which volume value do you want?",
                    "steps": [],
                }
            ),
        ]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Change the volume.")
    events = run_task(manager, approve=None)
    assert final_event(events).state is TaskState.WAITING_CLARIFICATION
    assert state.volume == 50
    assert all(not step.result for step in task.steps)


def test_planner_feedback_call_uses_one_attempt() -> None:
    from sunday.core.planner import StructuredPlanner
    from sunday.core.schemas import ToolCategory

    provider = ScriptedProvider([action(("note.read", {"title": "x"}))])
    planner = StructuredPlanner(provider, Settings(provider="mock"), REGISTRY)
    outcome = planner.propose(
        "Read the note x.", [ToolCategory.NOTES], feedback="missing something", max_attempts=1
    )
    assert outcome.attempts == 1
    assert len(provider.requests) == 1
    prompt = "\n".join(message.content for message in provider.requests[0].messages)
    assert "rejected by validation" in prompt
