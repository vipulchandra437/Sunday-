"""Batch 6B: clarification is bound to its operation and cannot be hijacked."""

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


@pytest.mark.parametrize("path", ["docs/Brave.txt", "docs/Calculator.txt", "docs/Notepad.txt"])
def test_file_clarification_never_opens_an_app(managers, path: str) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Open the file.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    follow_up = manager.submit(path)
    run_task(manager)
    assert state.running_apps == {}
    assert follow_up.plan is not None
    assert [step.tool for step in follow_up.plan.steps] == ["file.read"]
    assert follow_up.plan.steps[0].args["path"] == path


def test_genuine_app_clarification_still_works(managers) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Open it.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    follow_up = manager.submit("Calculator.")
    run_task(manager)
    assert "calculator" in state.running_apps
    assert follow_up.plan.steps[0].tool == "app.open"


@pytest.mark.parametrize("unrelated", ["What time is it?", "How are you?", "Open Calculator."])
def test_unrelated_answer_is_not_used_as_a_note_title(managers, unrelated: str) -> None:
    state = SimulationState()
    provider = ScriptedProvider(
        [action(("note.create", {"title": "Buy milk", "content": "buy milk"})), CLARIFY]
    )
    manager = managers(provider, state=state)
    manager.submit("Write a note saying buy milk.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    before = dict(state.notes)
    manager.submit(unrelated)
    run_task(manager)
    assert state.notes == before


def test_explicit_title_completes_the_note_with_its_content(managers) -> None:
    provider = ScriptedProvider(
        [action(("note.create", {"title": "Buy milk", "content": "buy milk"})), CLARIFY]
    )
    state = SimulationState()
    manager = managers(provider, state=state)
    manager.submit("Write a note saying buy milk.")
    final_event(run_task(manager))
    follow_up = manager.submit("Shopping")
    run_task(manager)
    assert follow_up.plan is not None
    assert follow_up.plan.steps[0].tool == "note.create"
    assert follow_up.plan.steps[0].args["title"] == "Shopping"
    assert "buy milk" in str(follow_up.plan.steps[0].args.get("content", ""))


@pytest.mark.parametrize(
    "answer",
    [
        "\u0905\u092d\u0940 \u0915\u093f\u0924\u0928\u0947 \u092c\u091c\u0947 \u0939\u0948\u0902",
        "\u0906\u092a \u0915\u0948\u0938\u0947 \u0939\u0948\u0902",
        "\u0915\u0948\u0932\u0915\u0941\u0932\u0947\u091f\u0930 \u0916\u094b\u0932\u094b",
        "Abhi kitne baje hain",
        "Kaise ho",
        "Calculator kholo",
    ],
)
def test_multilingual_unrelated_answer_is_not_a_note_title(managers, answer: str) -> None:
    state = SimulationState()
    provider = ScriptedProvider(
        [action(("note.create", {"title": "Buy milk", "content": "buy milk"})), CLARIFY]
    )
    manager = managers(provider, state=state)
    manager.submit("Write a note saying buy milk.")
    final_event(run_task(manager))
    before = dict(state.notes)
    manager.submit(answer)
    run_task(manager)
    assert state.notes == before, answer


def test_quoted_question_style_title_is_accepted(managers) -> None:
    from sunday.core.task_manager import AgentTaskManager

    assert AgentTaskManager._unrelated_answer('"What time is it?"') is False


def test_pending_file_request_never_becomes_an_app_open(managers) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Open the file.")
    final_event(run_task(manager))
    follow_up = manager.submit("Brave")
    run_task(manager)
    assert state.running_apps == {}
    assert follow_up.plan is not None
    assert [step.tool for step in follow_up.plan.steps] == ["file.read"]


def test_pending_note_read_cannot_become_an_app_open(managers) -> None:
    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Open the note.")
    assert final_event(run_task(manager)).state is TaskState.WAITING_CLARIFICATION
    assert manager._pending_clarification.operation == "note.read"
    manager.submit("Brave.")
    run_task(manager)
    assert state.running_apps == {}


def test_ambiguous_descriptor_cannot_authorize_a_guessed_operation(managers) -> None:
    from sunday.core.task_manager import _PendingClarification

    state = SimulationState()
    manager = managers(ScriptedProvider([]), state=state)
    manager.submit("Close it.")
    final_event(run_task(manager))
    pending = manager._pending_clarification
    if pending is not None:
        manager._pending_clarification = _PendingClarification(
            task_id=pending.task_id,
            generation=pending.generation,
            expires_at=pending.expires_at,
            original_text="Open it.",  # would previously have allowed an app open
            intent=pending.intent,
            operation=None,
            missing_argument=None,
        )
    manager.submit("Brave.")
    run_task(manager)
    assert state.running_apps == {}


def _no_old_operation(plan) -> bool:
    return plan is None or all(step.tool != "file.read" for step in plan.steps)


def test_expired_clarification_cannot_execute(managers) -> None:
    now = [0.0]
    manager = managers(ScriptedProvider([]), clock=lambda: now[0])
    manager.submit("Open the file.")
    final_event(run_task(manager))
    now[0] = 10_000.0
    follow = manager.submit("docs/readme.txt")
    run_task(manager)
    assert _no_old_operation(follow.plan)


def test_cancelled_clarification_cannot_execute(managers) -> None:
    manager = managers(ScriptedProvider([]))
    manager.submit("Open the file.")
    final_event(run_task(manager))
    manager.clear()
    follow = manager.submit("docs/readme.txt")
    run_task(manager)
    assert _no_old_operation(follow.plan)


def test_other_session_cannot_reuse_clarification(managers) -> None:
    first = managers(ScriptedProvider([]))
    second = managers(ScriptedProvider([]))
    first.submit("Open the file.")
    final_event(run_task(first))
    follow = second.submit("docs/readme.txt")
    run_task(second)
    assert _no_old_operation(follow.plan)


def test_repeated_answer_executes_once(managers) -> None:
    manager = managers(ScriptedProvider([]))
    manager.submit("Open the file.")
    final_event(run_task(manager))
    first = manager.submit("docs/readme.txt")
    run_task(manager)
    assert first.plan is not None
    assert [step.tool for step in first.plan.steps] == ["file.read"]
    second = manager.submit("docs/readme.txt")
    run_task(manager)
    assert _no_old_operation(second.plan)


def test_unrelated_request_clears_pending(managers) -> None:
    manager = managers(ScriptedProvider(["Hello! How can I help?"]))
    manager.submit("Open the file.")
    final_event(run_task(manager))
    manager.submit("Hello SUNDAY")
    run_task(manager)
    assert manager._pending_clarification is None
    follow = manager.submit("docs/readme.txt")
    run_task(manager)
    assert _no_old_operation(follow.plan)


def test_valid_answer_creates_exactly_one_note_with_content(managers) -> None:
    state = SimulationState()
    provider = ScriptedProvider(
        [action(("note.create", {"title": "Buy milk", "content": "buy milk"})), CLARIFY]
    )
    manager = managers(provider, state=state)
    manager.submit("Write a note saying buy milk.")
    final_event(run_task(manager))
    before = len(state.notes)
    manager.submit("Groceries")
    run_task(manager)
    assert len(state.notes) == before + 1
    assert state.notes["Groceries"].content.startswith("buy milk")


@pytest.mark.parametrize(
    ("text", "follow"),
    [
        ("Open Calculator and read a note.", "Shopping."),
        ("Open Brave and write a note saying buy milk.", "Groceries."),
    ],
)
def test_compound_clarification_never_executes_a_fragment(managers, text: str, follow: str) -> None:
    state = SimulationState()
    provider = ScriptedProvider([action(("app.open", {"app_id": "calculator"})), CLARIFY])
    manager = managers(provider, state=state)
    manager.submit(text)
    assert final_event(run_task(manager, approve=None)).state is TaskState.WAITING_CLARIFICATION
    after = manager.submit(follow)
    final = final_event(run_task(manager))
    assert state.running_apps == {}
    assert after.plan is None
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert "restate" in final.message.lower()


@pytest.mark.parametrize(
    ("text", "follow"),
    [
        (
            "\u0915\u0948\u0932\u0915\u0941\u0932\u0947\u091f\u0930 "
            "\u0916\u094b\u0932\u094b \u0914\u0930 "
            "\u090f\u0915 \u0928\u094b\u091f "
            "\u092a\u0922\u093c\u094b\u0964",
            "Shopping.",
        ),
        ("Calculator kholo aur ek note padho.", "Shopping."),
        ("Read a note and list files.", "Shopping."),
    ],
)
def test_compound_guard_is_multilingual_and_not_app_only(managers, text: str, follow: str) -> None:
    state = SimulationState()
    provider = ScriptedProvider([action(("app.open", {"app_id": "calculator"})), CLARIFY])
    manager = managers(provider, state=state)
    manager.submit(text)
    final_event(run_task(manager, approve=None))
    after = manager.submit(follow)
    final = final_event(run_task(manager))
    assert state.running_apps == {}
    assert after.plan is None
    assert "restate" in final.message.lower()


def test_unrelated_request_while_compound_pending_is_independent(managers) -> None:
    state = SimulationState()
    provider = ScriptedProvider(
        [action(("app.open", {"app_id": "calculator"})), CLARIFY, "It is noon."]
    )
    manager = managers(provider, state=state)
    manager.submit("Open Calculator and read a note.")
    final_event(run_task(manager, approve=None))
    task = manager.submit("What time is it?")
    final_event(run_task(manager))
    assert state.running_apps == {}
    assert task.plan is None


def test_reply_after_restatement_cannot_revive_the_old_operation(managers) -> None:
    state = SimulationState()
    provider = ScriptedProvider([action(("app.open", {"app_id": "calculator"})), CLARIFY])
    manager = managers(provider, state=state)
    manager.submit("Open Calculator and read a note.")
    final_event(run_task(manager, approve=None))
    manager.submit("Shopping.")
    final_event(run_task(manager))
    again = manager.submit("Shopping.")
    run_task(manager)
    assert state.running_apps == {}
    assert again.plan is None or all(step.tool != "note.read" for step in again.plan.steps)


@pytest.mark.parametrize(
    "text",
    [
        "Read the note ideas and read a note.",
        "Ideas note padho aur ek note padho.",
    ],
)
def test_same_family_compound_does_not_resolve_a_fragment(managers, text: str) -> None:
    state = SimulationState()
    provider = ScriptedProvider([action(("note.read", {"title": "invented"})), CLARIFY])
    manager = managers(provider, state=state)
    manager.submit(text)
    final_event(run_task(manager, approve=None))
    after = manager.submit("Shopping.")
    final = final_event(run_task(manager))
    assert after.plan is None, text
    assert "restate" in final.message.lower(), text
