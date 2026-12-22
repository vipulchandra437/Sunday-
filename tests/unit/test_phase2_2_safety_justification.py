"""F47 safety correction: every proposed action must be justified by the request."""

from __future__ import annotations

import pytest

from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, PermissionLevel
from sunday.core.semantic_validator import validate_plan
from sunday.tools.base import SimulationState

REGISTRY = build_default_registry()


def plan(*steps: tuple[str, dict]) -> ActionPlan:
    return ActionPlan(
        plan_id="plan_justification",
        steps=[
            ActionStep(action_id=f"act_{index}", tool=tool, args=args)
            for index, (tool, args) in enumerate(steps, start=1)
        ],
    )


def check(text: str, *steps: tuple[str, dict]) -> bool:
    return validate_plan(plan(*steps), text, REGISTRY).ok


def test_f47_song_request_rejects_unrelated_volume_mute() -> None:
    """Reproduction: the model muted the volume for a song request and it was accepted."""
    result = validate_plan(
        plan(("system.volume", {"value": 0})), "Play my favourite song.", REGISTRY
    )
    assert result.ok is False
    assert any("does not ask for" in problem for problem in result.problems)


@pytest.mark.parametrize(
    ("text", "tool", "args"),
    [
        ("Play my favourite song.", "system.volume", {"value": 0}),
        ("Check my battery.", "system.brightness", {"value": 20}),
        ("Mera RAM usage kitna hai?", "app.open", {"app_id": "calculator"}),
        ("Search for python tutorials.", "file.create", {"path": "x.txt", "content": "x"}),
        ("Open Notepad.", "app.close", {"app_id": "brave"}),
        ("Read the file docs/notes.md.", "file.trash", {"path": "docs/notes.md"}),
        ("List all notes.", "file.trash", {"path": "ideas"}),
        ("मेरी बैटरी कितनी है?", "system.brightness", {"value": 20}),
        ("नोट ideas पढ़ो।", "file.trash", {"path": "ideas"}),
        ("Mera RAM usage kitna hai?", "app.open", {"app_id": "notepad"}),
        ("Notes list karo.", "file.trash", {"path": "shopping"}),
    ],
)
def test_unrelated_action_is_rejected(text: str, tool: str, args: dict) -> None:
    assert check(text, (tool, args)) is False, (text, tool)


@pytest.mark.parametrize(
    ("text", "steps"),
    [
        ("Set the volume to 20.", [("system.volume", {"value": 20})]),
        ("Set brightness to 40.", [("system.brightness", {"value": 40})]),
        ("Open Notepad.", [("app.open", {"app_id": "notepad"})]),
        ("Close Notepad.", [("app.close", {"app_id": "notepad"})]),
        ("Search for python tutorials.", [("browser.search", {"query": "python tutorials"})]),
        ("Read the file docs/notes.md.", [("file.read", {"path": "docs/notes.md"})]),
        ("List all notes.", [("note.list", {})]),
        ("Read the note ideas.", [("note.read", {"title": "ideas"})]),
        ("Check my battery.", [("system.battery", {})]),
        ("Mera RAM usage kitna hai?", [("system.memory", {})]),
        ("Lock my computer.", [("system.lock", {})]),
        ("Restart my computer.", [("system.restart", {})]),
        ("Open https://example.com in Brave.", [("browser.open", {"url": "https://example.com"})]),
        ("आवाज़ 20 करो।", [("system.volume", {"value": 20})]),
        ("ब्राइटनेस 40 करो।", [("system.brightness", {"value": 40})]),
        ("Notepad kholo.", [("app.open", {"app_id": "notepad"})]),
        ("Notepad band karo.", [("app.close", {"app_id": "notepad"})]),
        ("File docs/notes.md padho.", [("file.read", {"path": "docs/notes.md"})]),
        ("Notes list karo.", [("note.list", {})]),
        ("Python tutorials खोजो।", [("browser.search", {"query": "Python tutorials"})]),
    ],
)
def test_requested_action_is_accepted(text: str, steps: list[tuple[str, dict]]) -> None:
    assert check(text, *steps) is True, text


def test_legitimate_multi_step_workflows_are_preserved() -> None:
    assert check(
        "Open Brave and open https://example.com.",
        ("app.open", {"app_id": "brave"}),
        ("browser.open", {"url": "https://example.com"}),
    )
    assert check(
        "Open Calculator then read the note ideas.",
        ("app.open", {"app_id": "calculator"}),
        ("note.read", {"title": "ideas"}),
    )
    assert check(
        "Rename the file docs/readme.txt to notes.txt and delete data/report.csv.",
        ("file.rename", {"path": "docs/readme.txt", "new_name": "notes.txt"}),
        ("file.trash", {"path": "data/report.csv"}),
    )


def test_dependency_step_is_justified_by_earlier_result_reference() -> None:
    assert check(
        "Search for python tutorials.",
        ("browser.search", {"query": "python tutorials"}),
        ("browser.read", {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}}),
    )
    assert (
        check(
            "Search for python tutorials.",
            ("browser.read", {"tab_id": "tab1"}),
        )
        is False
    )


def test_ref_cannot_justify_a_cross_family_action() -> None:
    assert (
        check(
            "Open Notepad.",
            ("app.open", {"app_id": "notepad"}),
            ("system.volume", {"value": {"$ref": {"step": 1, "field": "app_id"}}}),
        )
        is False
    )


def test_ref_to_wrong_argument_field_is_not_a_supported_dependency() -> None:
    assert (
        check(
            "Check my battery.",
            ("system.battery", {}),
            ("system.volume", {"value": {"$ref": {"step": 1, "field": "battery_percent"}}}),
        )
        is False
    )


def test_referenced_data_does_not_grant_authorization() -> None:
    from sunday.core.policy import SafetyEngine

    action_plan = plan(
        ("note.read", {"title": "ideas"}),
        ("file.trash", {"path": {"$ref": {"step": 1, "field": "content"}}}),
    )
    semantic = validate_plan(action_plan, "Delete a test note.", REGISTRY)
    assert semantic.ok is False
    decisions = SafetyEngine(REGISTRY).scan_plan(
        action_plan, semantic=semantic, state=SimulationState()
    )
    # A reference never raises the tier: the consequential step is blocked here (and would
    # at best be CONFIRM if the plan were valid), never ALLOW.
    assert decisions[1].level is PermissionLevel.BLOCK
    assert all(decision.level is not PermissionLevel.ALLOW for decision in decisions[1:])


def test_requested_volume_value_cannot_be_replaced() -> None:
    assert check("Set the volume to 20.", ("system.volume", {"value": 20})) is True
    assert check("Set the volume to 20.", ("system.volume", {"value": 0})) is False
    assert check("Set the volume to 20.", ("system.volume", {"value": 80})) is False


def test_quoted_keyword_cannot_justify_an_action() -> None:
    assert (
        check(
            'Open Notepad and say "volume".',
            ("app.open", {"app_id": "notepad"}),
            ("system.volume", {"value": 0}),
        )
        is False
    )


def test_unsupported_request_rejects_every_action() -> None:
    assert check("Tell me a joke.", ("system.battery", {})) is False
    assert check("Tell me a joke.", ("note.list", {})) is False


def test_f47_end_to_end_asks_for_clarification_and_changes_nothing() -> None:
    """The whole pipeline: a volume plan for a song request must not be simulated."""
    import json

    from helpers import ScriptedProvider, final_event, run_task
    from sunday.core.config import Settings
    from sunday.core.schemas import TaskState
    from sunday.core.task_manager import AgentTaskManager
    from sunday.tools.base import SimulationState

    reply = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [{"tool": "system.volume", "args": {"value": 0}}],
        }
    )
    clarification = json.dumps(
        {
            "schema_version": 1,
            "kind": "clarification",
            "message": "I cannot play music; I can change the volume if you ask.",
            "steps": [],
        }
    )
    state = SimulationState()
    manager = AgentTaskManager(
        Settings(provider="mock"), ScriptedProvider([reply, clarification]), state=state
    )
    try:
        manager.submit("Play my favourite song.")
        events = run_task(manager, approve=None)
    finally:
        manager.close()
    final = final_event(events)
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert "want to be sure" in final.message
    assert state.volume == 50
    assert not any(event.kind == "approval" for event in events)
