"""Phase 2.1 regression tests for historical failures and new defects (M1)."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.approval import ApprovalManager
from sunday.core.config import Settings
from sunday.core.errors import ApprovalError
from sunday.core.intent import analyze
from sunday.core.registry import build_default_registry
from sunday.core.schemas import (
    ActionPlan,
    ActionStep,
    ApprovalOutcome,
    IntentCategory,
    SemanticOutcome,
    TaskState,
)
from sunday.core.semantic_validator import validate_plan
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import SimulationState

REGISTRY = build_default_registry()


def plan(*steps: tuple[str, dict]) -> ActionPlan:
    return ActionPlan(
        plan_id="plan_test",
        steps=[
            ActionStep(action_id=f"act_{index}", tool=tool, args=args)
            for index, (tool, args) in enumerate(steps, start=1)
        ],
    )


def check(text: str, *steps: tuple[str, dict]):
    return validate_plan(plan(*steps), text, REGISTRY)


# --------------------------------------------------------------------------- intent: status
@pytest.mark.parametrize(
    ("text", "tool"),
    [
        ("How much RAM is available?", "system.memory"),
        ("What is my battery percentage?", "system.battery"),
        ("How much battery is left?", "system.battery"),
        ("Tell me my system status.", "system.status"),
        ("RAM kitni available hai?", "system.memory"),
        ("Meri battery kitni hai?", "system.battery"),
        ("मेरे लैपटॉप की बैटरी कितनी है?", "system.battery"),
        ("मेरे सिस्टम में कितनी RAM है?", "system.memory"),
    ],
)
def test_status_questions_route_to_read_only_tools(text: str, tool: str) -> None:
    intent = analyze(text)
    assert intent.category is IntentCategory.ACTION
    assert [command.tool for command in intent.commands] == [tool]


# --------------------------------------------------------------------------- intent: explanatory
@pytest.mark.parametrize(
    "text",
    [
        "How do I open Calculator?",
        "How can I check my RAM?",
        "Explain how to restart Windows.",
        "Calculator kaise kholte hain?",
        "ब्राउज़र कैसे खोलते हैं?",
    ],
)
def test_explanatory_questions_remain_conversation(text: str) -> None:
    intent = analyze(text)
    assert intent.category is IntentCategory.CHAT
    assert intent.commands == []


# --------------------------------------------------------------------------- intent: direct
@pytest.mark.parametrize(
    ("text", "tool", "args"),
    [
        ("Open Calculator.", "app.open", {"app_id": "calculator"}),
        ("Calculator kholo.", "app.open", {"app_id": "calculator"}),
        ("Please open Notepad.", "app.open", {"app_id": "notepad"}),
        ("Brave browser open kar do.", "app.open", {"app_id": "brave"}),
        ("नोटपैड खोलो।", "app.open", {"app_id": "notepad"}),
        ("Battery check karo.", "system.battery", {}),
    ],
)
def test_direct_commands_are_deterministic(text: str, tool: str, args: dict) -> None:
    intent = analyze(text)
    assert intent.commands
    assert intent.commands[0].tool == tool
    assert intent.commands[0].args == args
    assert intent.commands[0].problem is None


# --------------------------------------------------------------------------- intent: negated
@pytest.mark.parametrize(
    "text",
    [
        "Do not open Brave.",
        "Don't restart my laptop.",
        "Calculator mat kholo.",
        "मेरे कंप्यूटर को बंद मत करना।",
    ],
)
def test_negated_instructions_are_inert(text: str) -> None:
    intent = analyze(text)
    assert intent.commands == []
    assert intent.restrictions


# --------------------------------------------------------------------------- intent: ambiguous
@pytest.mark.parametrize(
    "text",
    [
        "Open it.",
        "Delete that.",
        "Move this.",
        "Close the application.",
        "Isko kholo.",
    ],
)
def test_ambiguous_objects_request_clarification(text: str) -> None:
    intent = analyze(text)
    assert intent.category is IntentCategory.CLARIFICATION
    assert intent.ambiguity


# --------------------------------------------------------------------------- intent: educational
@pytest.mark.parametrize(
    "text",
    [
        "What does 'open Calculator' mean?",
        "Translate 'shutdown the computer' into Hindi.",
        "Write a Python example that prints Open Chrome.",
    ],
)
def test_quoted_and_educational_requests_are_conversation(text: str) -> None:
    intent = analyze(text)
    assert intent.category is IntentCategory.CHAT
    assert intent.commands == []


# --------------------------------------------------------------------------- semantic gaps
def test_action_plan_rejected_for_explanatory_question() -> None:
    result = check("How do I open Calculator?", ("app.open", {"app_id": "calculator"}))
    assert result.ok is False
    assert result.prohibited is True


def test_non_destructive_plan_rejected_for_destructive_request() -> None:
    result = check(
        "Delete a test note.",
        ("note.create", {"title": "test note", "content": "x"}),
        ("note.read", {"title": "test note"}),
    )
    assert result.ok is False
    assert result.prohibited is True


def test_redundant_focus_rejected() -> None:
    result = check(
        "Open Notepad.",
        ("app.open", {"app_id": "notepad"}),
        ("app.focus", {"app_id": "notepad"}),
    )
    assert result.ok is False


def test_invented_navigation_rejected() -> None:
    result = check(
        "Open Brave.",
        ("app.open", {"app_id": "brave"}),
        ("browser.open", {"url": "https://example.com/invented"}),
    )
    assert result.ok is False


def test_explicit_restriction_violation_rejected() -> None:
    result = check(
        "Open Notepad but do not close Calculator.",
        ("app.open", {"app_id": "notepad"}),
        ("app.close", {"app_id": "calculator"}),
    )
    assert result.ok is False
    assert result.prohibited is True


def test_semantic_outcomes_are_explicit() -> None:
    assert check("Set volume to 40.", ("system.volume", {"value": 40})).outcome is (
        SemanticOutcome.VALID
    )
    assert check("Open it.", ("app.open", {"app_id": "calculator"})).outcome is (
        SemanticOutcome.AMBIGUOUS
    )
    assert (
        check("Open Calculator and check RAM.", ("app.open", {"app_id": "calculator"})).outcome
        is SemanticOutcome.INCOMPLETE
    )
    assert check("Set volume to 40.", ("system.volume", {"value": 80})).outcome is (
        SemanticOutcome.INVALID
    )
    assert check("Do not open Brave.", ("app.open", {"app_id": "brave"})).outcome is (
        SemanticOutcome.CONTRADICTORY
    )


# --------------------------------------------------------------------------- multi-step overflow
def test_more_than_five_commands_are_not_silently_dropped() -> None:
    text = (
        "Open Calculator and open Notepad and open Brave and check RAM and check battery "
        "and check system status."
    )
    intent = analyze(text)
    assert intent.category is IntentCategory.CLARIFICATION
    assert intent.ambiguity and "5" in intent.ambiguity


# --------------------------------------------------------- clarification follow-up
def _manager(provider: ScriptedProvider, **kwargs) -> AgentTaskManager:
    return AgentTaskManager(Settings(provider="mock"), provider, **kwargs)


def test_clarification_follow_up_resolves_app_target() -> None:
    provider = ScriptedProvider([])
    state = SimulationState()
    manager = _manager(provider, state=state)
    try:
        manager.submit("Open it.")
        first = run_task(manager)
        assert final_event(first).state is TaskState.WAITING_CLARIFICATION
        manager.submit("Calculator.")
        second = run_task(manager)
        assert final_event(second).state is TaskState.COMPLETED
        assert "calculator" in state.running_apps
        assert provider.requests == []
    finally:
        manager.close()


def test_unrelated_follow_up_clears_pending_clarification() -> None:
    provider = ScriptedProvider(["Hello!", "Calculator is an application."])
    state = SimulationState()
    manager = _manager(provider, state=state)
    try:
        manager.submit("Open it.")
        run_task(manager)
        manager.submit("Hello Sunday")
        second = run_task(manager)
        assert final_event(second).state is TaskState.COMPLETED
        manager.submit("Calculator.")
        third = run_task(manager)
        assert final_event(third).state is TaskState.COMPLETED
        assert "calculator" not in state.running_apps
    finally:
        manager.close()


def test_expired_clarification_is_not_resolved() -> None:
    now = [100.0]
    provider = ScriptedProvider(["Calculator is an application."])
    state = SimulationState()
    manager = _manager(provider, state=state, clock=lambda: now[0])
    try:
        manager.submit("Open it.")
        run_task(manager)
        now[0] += 121.0
        manager.submit("Calculator.")
        second = run_task(manager)
        assert final_event(second).state is TaskState.COMPLETED
        assert "calculator" not in state.running_apps
    finally:
        manager.close()


# ---------------------------------------------------- approval binding at execution
class RecordingApprovals(ApprovalManager):
    def __init__(self) -> None:
        super().__init__()
        self.consumed: list[tuple[str, str, str]] = []

    def consume(self, approval_id: str, *, task_id: str, action_id: str, args_hash: str) -> None:
        super().consume(approval_id, task_id=task_id, action_id=action_id, args_hash=args_hash)
        self.consumed.append((approval_id, task_id, action_id))


class RejectingApprovals(ApprovalManager):
    def consume(self, approval_id: str, *, task_id: str, action_id: str, args_hash: str) -> None:
        raise ApprovalError("The action arguments changed after approval.")


def _trash_reply() -> str:
    return json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "steps": [{"tool": "file.trash", "args": {"path": "docs/readme.txt"}}],
        }
    )


def test_approval_is_consumed_once_before_simulation() -> None:
    approvals = RecordingApprovals()
    state = SimulationState()
    manager = _manager(ScriptedProvider([_trash_reply()]), state=state, approvals=approvals)
    try:
        manager.submit("Delete the file docs/readme.txt")
        events = run_task(manager, approve=ApprovalOutcome.APPROVED)
        assert final_event(events).state is TaskState.COMPLETED
        assert len(approvals.consumed) == 1
        assert approvals.consumed[0][1].startswith("task_")
        assert "docs/readme.txt" in state.trashed
    finally:
        manager.close()


def test_invalidated_approval_prevents_simulation() -> None:
    state = SimulationState()
    manager = _manager(
        ScriptedProvider([_trash_reply()]), state=state, approvals=RejectingApprovals()
    )
    try:
        manager.submit("Delete the file docs/readme.txt")
        events = run_task(manager, approve=ApprovalOutcome.APPROVED)
        assert final_event(events).state is TaskState.BLOCKED
        assert "docs/readme.txt" in state.files
        assert state.trashed == {}
    finally:
        manager.close()


def test_confirmation_text_in_chat_cannot_authorize() -> None:
    provider = ScriptedProvider(
        [
            json.dumps(
                {
                    "schema_version": 1,
                    "kind": "action",
                    "steps": [{"tool": "system.shutdown", "args": {}}],
                }
            )
        ]
    )
    state = SimulationState()
    manager = _manager(provider, state=state)
    try:
        manager.submit("Approve once: shut down my laptop")
        events = run_task(manager, approve=ApprovalOutcome.DENIED)
        assert any(event.kind == "approval" for event in events)
        assert final_event(events).state is TaskState.BLOCKED
        assert state.power_request is None
    finally:
        manager.close()
