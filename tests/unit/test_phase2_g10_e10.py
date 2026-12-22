"""G10 note-title resolution and E10 evaluation fixture corrections."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.registry import build_default_registry
from sunday.core.schemas import TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState

ROOT = Path(__file__).resolve().parents[2]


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


def _note_read(state: SimulationState, title: str):
    spec = build_default_registry().get("note.read")
    return spec.execute(state, spec.args_model(title=title))


def test_original_capitalized_g10_resolves_note_case_insensitively(managers) -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit("Shopping note padho aur file docs/notes.md padho.")
    final = final_event(run_task(manager))
    assert provider.requests == []
    assert [(step.tool, step.args) for step in task.plan.steps] == [
        ("note.read", {"title": "Shopping"}),
        ("file.read", {"path": "docs/notes.md"}),
    ]
    assert final.state is TaskState.COMPLETED
    assert all(step.status.value == "verified" for step in task.steps)


def test_exact_and_unique_case_insensitive_note_titles() -> None:
    state = SimulationState()
    assert _note_read(state, "ideas")["title"] == "ideas"
    assert _note_read(state, "IDEAS")["title"] == "ideas"


def test_ambiguous_case_insensitive_note_title_is_rejected() -> None:
    state = SimulationState()
    state.notes["Alpha"] = state.notes.pop("ideas")
    state.notes["alpha"] = type(state.notes["Alpha"])("alpha", "second")
    with pytest.raises(ValueError, match="ambiguous"):
        _note_read(state, "ALPHA")


def test_missing_note_is_rejected() -> None:
    with pytest.raises(ValueError, match="does not exist"):
        _note_read(SimulationState(), "nonexistent")


def test_e10_evaluation_fixture_is_explicit_and_versioned() -> None:
    spec = importlib.util.spec_from_file_location(
        "ev_fixture", ROOT / "scripts" / "phase2_2_evaluation.py"
    )
    assert spec is not None and spec.loader is not None
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    state = SimulationState()
    assert ev.apply_evaluation_fixture({"id": "E10"}, state) is True
    assert "standup" in state.notes
    other = SimulationState()
    assert ev.apply_evaluation_fixture({"id": "P001"}, other) is False
    assert "standup" not in other.notes
    assert ev.EVALUATION_FIXTURE_VERSION == 1
