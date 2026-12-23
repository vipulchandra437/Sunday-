"""Batch 7B-4: explicit repetition is clarified, never silently halved."""

from __future__ import annotations

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.intent import analyze
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


@pytest.fixture
def managers():
    created: list[AgentTaskManager] = []

    def factory(provider=None, **kwargs) -> AgentTaskManager:
        manager = AgentTaskManager(
            Settings(provider="mock"), provider or ScriptedProvider([]), **kwargs
        )
        created.append(manager)
        return manager

    yield factory
    for manager in created:
        manager.close()


@pytest.mark.parametrize(
    "text",
    [
        "Read the shopping note twice.",
        "Open Calculator twice.",
        "Shopping note do baar padho.",
        "\u0936\u0949\u092a\u093f\u0902\u0917 \u0928\u094b\u091f "
        "\u0926\u094b \u092c\u093e\u0930 \u092a\u0922\u093c\u094b\u0964",
        "Read the shopping note and then read it again.",
    ],
)
def test_explicit_repetition_is_clarified_with_no_execution(managers, text: str) -> None:
    state = SimulationState()
    manager = managers(state=state)
    task = manager.submit(text)
    final = final_event(run_task(manager))
    assert final.state.value == "waiting_clarification", text
    assert task.steps == [], text
    assert state.snapshot()["notes"] == ["ideas", "shopping"], text


@pytest.mark.parametrize(
    "text",
    [
        "Read the shopping note.",
        'Create a note titled "Twice".',
        "Search for Think Twice.",
    ],
)
def test_repetition_words_in_valid_contexts_still_work(text: str) -> None:
    result = analyze(text)
    assert result.category.value != "clarification", text


def test_repetition_inside_note_payload_is_literal() -> None:
    result = analyze('Write a note titled Reminder saying "Read the shopping note twice."')
    assert result.category.value != "clarification"
    assert [c.tool for c in result.commands if c.tool == "note.read"] == []
