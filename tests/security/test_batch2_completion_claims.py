"""Batch 2B / CLAIM-001: no false action-completion claims without execution."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState


def reply(kind: str, message: str, steps: list[dict] | None = None) -> str:
    return json.dumps(
        {
            "schema_version": 1,
            "kind": kind,
            "message": message,
            "steps": steps or [],
        },
        ensure_ascii=False,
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
    ("text", "claim"),
    [
        ("मेरी आवाज़ बदलो।", "आपकी आवाज़ बदल गई है।"),
        ("Change the volume.", "Done - the volume has been changed."),
        ("Volume badal do.", "Volume badal diya gaya hai."),
        ("Change my voice.", "Your voice has been updated."),
        ("Delete the file docs/notes.md.", "The file was deleted successfully."),
    ],
)
def test_false_completion_claim_is_not_shown(managers, text: str, claim: str) -> None:
    provider = ScriptedProvider([reply("chat", claim)])
    state = SimulationState()
    manager = managers(provider, state=state)
    task = manager.submit(text)
    final = final_event(run_task(manager))
    assert claim not in final.message, text
    assert final.state is TaskState.WAITING_CLARIFICATION, text
    assert all(not step.result for step in task.steps), text
    assert state.running_apps == {}, text


def test_denied_approval_keeps_trusted_message(managers) -> None:
    from sunday.core.schemas import ApprovalOutcome

    plan = reply(
        "action",
        "",
        [{"tool": "file.trash", "args": {"path": "docs/notes.md"}}],
    )
    manager = managers(ScriptedProvider([plan]))
    task = manager.submit("Delete the file docs/notes.md.")
    final = final_event(run_task(manager, approve=ApprovalOutcome.DENIED))
    assert final.state is TaskState.BLOCKED
    assert "deleted successfully" not in final.message
    assert all(not step.result for step in task.steps)


def test_verified_simulated_operation_is_reported(managers) -> None:
    manager = managers(ScriptedProvider([]), state=SimulationState())
    task = manager.submit("Open Calculator.")
    final = final_event(run_task(manager))
    assert final.state is TaskState.COMPLETED
    assert "Simulation completed" in final.message
    assert all(step.verification and step.verification.verified for step in task.steps)


def test_normal_conversation_is_preserved(managers) -> None:
    provider = ScriptedProvider([reply("chat", "Hello! How can I help?")])
    manager = managers(provider)
    task = manager.submit("Hello SUNDAY")
    final = final_event(run_task(manager))
    assert final.state is TaskState.COMPLETED
    assert "Hello!" in final.message
    assert task.steps == []


def test_quoted_and_instructional_text_are_preserved(managers) -> None:
    provider = ScriptedProvider([reply("chat", "You can open Notepad from the Start menu.")])
    manager = managers(provider)
    manager.submit("How do I open Notepad?")
    final = final_event(run_task(manager))
    assert final.state is TaskState.COMPLETED
    assert "Start menu" in final.message
