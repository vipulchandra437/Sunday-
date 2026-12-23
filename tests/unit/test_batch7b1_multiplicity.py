"""Batch 7B-1: required-operation multiplicity is preserved."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.intent import analyze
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


def run_with_spy(managers, provider, text, state=None):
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


def test_two_note_reads_one_missing_target_never_executes(managers) -> None:
    provider = ScriptedProvider([action(("note.read", {"title": "shopping"}))])
    task, final, state, calls = run_with_spy(
        managers, provider, "Read the shopping note and then read another note."
    )
    assert calls == []
    assert final.state.value in ("waiting_clarification", "failed", "blocked")
    assert all(not step.result for step in task.steps)
    assert state.snapshot()["notes"] == ["ideas", "shopping"]


def test_two_explicit_note_reads_execute_in_order(managers) -> None:
    task, final, _state, calls = run_with_spy(
        managers, ScriptedProvider([]), "Read the shopping note and then read the ideas note."
    )
    assert final.state.value == "completed"
    assert calls == ["note.read", "note.read"]
    assert task.plan is not None
    assert [(s.tool, s.args["title"]) for s in task.plan.steps] == [
        ("note.read", "shopping"),
        ("note.read", "ideas"),
    ]


def test_hindi_two_explicit_note_reads_execute_in_order(managers) -> None:
    _task, final, _state, calls = run_with_spy(
        managers, ScriptedProvider([]), "shopping नोट पढ़ो और ideas नोट पढ़ो।"
    )
    assert final.state.value == "completed"
    assert calls == ["note.read", "note.read"]


def test_literal_note_payload_is_not_two_operations() -> None:
    result = analyze("Write a note saying read the shopping note and read the ideas note.")
    assert [c.tool for c in result.commands if c.tool == "note.read"] == []


def test_model_dropping_the_second_note_read_is_rejected(managers) -> None:
    """Regression for the requirement-merge defect (kept red until corrected)."""
    provider = ScriptedProvider([action(("note.read", {"title": "shopping"}))])
    task, final, state, calls = run_with_spy(
        managers, provider, "Read my note shopping and read my note ideas."
    )
    assert calls == []
    assert final.state.value in ("waiting_clarification", "failed", "blocked")
    assert state.snapshot()["notes"] == ["ideas", "shopping"]


def test_merge_requirements_reconciles_one_to_one() -> None:
    from sunday.core.semantic_validator import _merge_requirements

    coarse = [("note.read", None), ("note.read", None)]
    # zero deterministic requirements: both coarse instances stay
    assert _merge_requirements([], coarse) == coarse
    # one deterministic read accounts for exactly one coarse read
    assert _merge_requirements([("note.read", "shopping")], coarse) == [
        ("note.read", "shopping"),
        ("note.read", None),
    ]
    # two corresponding deterministic reads account for both
    two = [("note.read", "shopping"), ("note.read", "ideas")]
    assert _merge_requirements(two, coarse) == two
    # one-to-one single case
    assert _merge_requirements([("note.read", "shopping")], [("note.read", None)]) == [
        ("note.read", "shopping")
    ]
    # distinct targets are preserved; repeated identical requirements are not collapsed
    assert _merge_requirements(
        [("note.read", "a")], [("note.read", None), ("note.read", None)]
    ) == [("note.read", "a"), ("note.read", None)]
