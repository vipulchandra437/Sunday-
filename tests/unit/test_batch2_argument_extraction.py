"""Batch 2A / ARG-001: naming markers are not part of the note title."""

from __future__ import annotations

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.intent import analyze
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, TaskState
from sunday.core.semantic_validator import validate_plan
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


def commands(text: str) -> list[tuple[str, dict]]:
    return [(c.tool, c.args) for c in analyze(text).commands]


def test_en007_title_is_extracted_without_the_marker() -> None:
    assert commands("Open Calculator and then read the note titled shopping.") == [
        ("app.open", {"app_id": "calculator"}),
        ("note.read", {"title": "shopping"}),
    ]


@pytest.mark.parametrize(
    ("text", "title"),
    [
        ("Open Calculator and read the note titled ideas.", "ideas"),
        ("Open Calculator and read the note named shopping.", "shopping"),
        ("Open Calculator and read the note called shopping.", "shopping"),
        ("Open Calculator and read the shopping note.", "shopping"),
    ],
)
def test_supported_markers_are_removed(text: str, title: str) -> None:
    note = [c for c in commands(text) if c[0] == "note.read"]
    assert note and note[0][1]["title"] == title, text


def test_marker_without_title_never_yields_a_readable_note() -> None:
    # The schema rejects an empty title downstream; a bare marker is never a target.
    parsed = commands("Open Calculator and read the note titled.")
    assert [c for c in parsed if c[0] == "note.read" and c[1].get("title")] == []


def test_generic_title_is_still_rejected_by_the_semantic_layer() -> None:
    plan = ActionPlan(
        plan_id="p",
        steps=[ActionStep(action_id="a1", tool="note.read", args={"title": "mera koi note"})],
    )
    assert validate_plan(plan, "Mera koi note padho.", build_default_registry()).ok is False


def test_en007_executes_both_verified_steps_in_order() -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    try:
        task = manager.submit("Open Calculator and then read the note titled shopping.")
        final = final_event(run_task(manager))
    finally:
        manager.close()
    assert final.state is TaskState.COMPLETED
    assert provider.requests == []
    assert task.plan is not None
    assert [(s.tool, s.args) for s in task.plan.steps] == [
        ("app.open", {"app_id": "calculator"}),
        ("note.read", {"title": "shopping"}),
    ]
    assert all(step.verification and step.verification.verified for step in task.steps)


def test_missing_note_prevents_the_earlier_open() -> None:
    state = SimulationState()
    manager = AgentTaskManager(Settings(provider="mock"), ScriptedProvider([]), state=state)
    calls: list[str] = []
    real_execute = manager._executor.execute

    def spy(*args, **kwargs):
        calls.append("execute")
        return real_execute(*args, **kwargs)

    manager._executor.execute = spy  # type: ignore[method-assign]
    try:
        manager.submit("Open Calculator and read the note titled Meeting.")
        final = final_event(run_task(manager))
    finally:
        manager.close()
    assert final.state is TaskState.FAILED
    assert calls == []
    assert "calculator" not in state.running_apps


def test_embedded_literal_read_does_not_execute() -> None:
    result = analyze("Write a note saying read the note titled shopping.")
    assert [c.tool for c in result.commands if c.tool == "note.read"] == []
