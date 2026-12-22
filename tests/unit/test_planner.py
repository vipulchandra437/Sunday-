"""Group B: structured planner, schema validation, bounded repair, dependencies."""

from __future__ import annotations

import json

from helpers import ScriptedProvider
from sunday.brain.providers.mock import MockProvider
from sunday.core.config import Settings
from sunday.core.planner import StructuredPlanner
from sunday.core.registry import build_default_registry
from sunday.core.schemas import PlanKind, ToolCategory

ALL_CATEGORIES = [
    ToolCategory.APPLICATIONS,
    ToolCategory.SYSTEM,
    ToolCategory.BROWSER,
    ToolCategory.FILESYSTEM,
    ToolCategory.NOTES,
]


def planner(replies: list[str | Exception]) -> tuple[StructuredPlanner, ScriptedProvider]:
    provider = ScriptedProvider(replies)
    return StructuredPlanner(
        provider, Settings(provider="mock"), build_default_registry()
    ), provider


def reply(**fields: object) -> str:
    return json.dumps({"schema_version": 1, **fields}, ensure_ascii=False)


def action(*steps: dict) -> str:
    return reply(kind="action", steps=list(steps))


def proposed(tool: str, args: dict, depends_on: list[int] | None = None) -> dict:
    step: dict = {"tool": tool, "args": args}
    if depends_on:
        step["depends_on"] = depends_on
    return step


def test_valid_single_step_plan() -> None:
    engine, provider = planner([action(proposed("app.open", {"app_id": "calculator"}))])
    outcome = engine.propose("Open Calculator", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.ACTION
    assert outcome.plan is not None
    step = outcome.plan.steps[0]
    assert step.action_id.startswith("act_")
    assert outcome.plan.plan_id.startswith("plan_")
    assert step.tool == "app.open"
    assert provider.requests[0].response_schema is not None
    assert provider.requests[0].temperature == 0.0


def test_valid_multi_step_plan_with_dependencies() -> None:
    engine, _ = planner(
        [
            action(
                proposed("app.open", {"app_id": "brave"}),
                proposed("browser.search", {"query": "python tutorials"}, depends_on=[1]),
            )
        ]
    )
    outcome = engine.propose("Open Brave and search Python tutorials", ALL_CATEGORIES)
    assert outcome.plan is not None
    first, second = outcome.plan.steps
    assert second.depends_on == [first.action_id]


def test_malformed_json_repaired_once() -> None:
    engine, provider = planner(
        ["not json at all", action(proposed("app.open", {"app_id": "notepad"}))]
    )
    outcome = engine.propose("Open Notepad", ALL_CATEGORIES)
    assert outcome.attempts == 2
    assert outcome.plan is not None
    assert len(provider.requests) == 2


def test_malformed_twice_requests_clarification() -> None:
    engine, provider = planner(["nope", "still nope"])
    outcome = engine.propose("Open Notepad", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.CLARIFICATION
    assert outcome.plan is None
    assert len(provider.requests) == 2  # never more than one repair


def test_unknown_tool_is_rejected_then_repaired() -> None:
    engine, _ = planner(
        [
            action(proposed("shell.run", {"command": "dir"})),
            action(proposed("app.open", {"app_id": "notepad"})),
        ]
    )
    outcome = engine.propose("Open Notepad", ALL_CATEGORIES)
    assert outcome.plan is not None
    assert outcome.plan.steps[0].tool == "app.open"


def test_tool_outside_selected_catalog_is_rejected() -> None:
    engine, provider = planner(
        [
            action(proposed("note.list", {})),
            action(proposed("note.list", {})),
        ]
    )
    outcome = engine.propose("Open Calculator", [ToolCategory.APPLICATIONS])
    assert outcome.kind is PlanKind.CLARIFICATION
    assert len(provider.requests) == 2


def test_additional_fields_rejected() -> None:
    engine, _ = planner(
        [
            action({"tool": "app.open", "args": {"app_id": "calculator"}, "extra": 1}),
            action(proposed("app.open", {"app_id": "calculator"})),
        ]
    )
    assert engine.propose("Open Calculator", ALL_CATEGORIES).plan is not None


def test_missing_arguments_rejected() -> None:
    engine, _ = planner(
        [action(proposed("app.open", {})), action(proposed("app.open", {"app_id": "calculator"}))]
    )
    outcome = engine.propose("Open Calculator", ALL_CATEGORIES)
    assert outcome.attempts == 2
    assert outcome.plan is not None


def test_invalid_types_rejected() -> None:
    engine, _ = planner(
        [
            action(proposed("system.volume", {"value": "loud"})),
            action(proposed("system.volume", {"value": 40})),
        ]
    )
    outcome = engine.propose("Set volume to 40", ALL_CATEGORIES)
    assert outcome.plan is not None
    assert outcome.plan.steps[0].args == {"value": 40}


def test_excessive_steps_rejected() -> None:
    six = [proposed("system.battery", {}) for _ in range(6)]
    engine, provider = planner([action(*six), action(proposed("system.battery", {}))])
    outcome = engine.propose("Check battery", ALL_CATEGORIES)
    assert outcome.plan is not None
    assert len(provider.requests) == 2


def test_model_cannot_grant_authorization() -> None:
    first = reply(
        kind="action",
        steps=[{"tool": "app.open", "args": {"app_id": "calculator", "approved": True}}],
    )
    engine, _ = planner([first, action(proposed("app.open", {"app_id": "calculator"}))])
    outcome = engine.propose("Open Calculator", ALL_CATEGORIES)
    assert outcome.plan is not None
    assert "approved" not in outcome.plan.steps[0].args


def test_model_supplied_action_id_rejected() -> None:
    engine, _ = planner(
        [
            action({"tool": "app.open", "args": {"app_id": "calculator"}, "action_id": "act_1"}),
            action(proposed("app.open", {"app_id": "calculator"})),
        ]
    )
    outcome = engine.propose("Open Calculator", ALL_CATEGORIES)
    assert outcome.plan is not None
    assert outcome.plan.steps[0].action_id != "act_1"


def test_reference_to_future_step_rejected() -> None:
    bad = action(
        proposed("browser.read", {"tab_id": {"$ref": {"step": 2, "field": "tab_id"}}}),
        proposed("browser.search", {"query": "python"}),
    )
    engine, provider = planner([bad, bad])
    outcome = engine.propose("Read the search results", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.CLARIFICATION
    assert outcome.plan is None
    assert outcome.error is not None and "earlier steps" in outcome.error
    assert len(provider.requests) == 2


def test_reference_to_unknown_output_field_rejected() -> None:
    engine, _ = planner(
        [
            action(
                proposed("app.open", {"app_id": "brave"}),
                proposed("browser.read", {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}}),
            ),
            action(proposed("app.open", {"app_id": "brave"})),
        ]
    )
    outcome = engine.propose("Open Brave and read a tab", ALL_CATEGORIES)
    # app.open has no tab_id output field, so the first reply is rejected and repaired.
    assert outcome.attempts == 2
    assert outcome.plan is not None


def test_duplicate_mutations_rejected() -> None:
    duplicate = action(
        proposed("note.create", {"title": "demo", "content": "x"}),
        proposed("note.create", {"title": "demo", "content": "x"}),
    )
    engine, _ = planner([duplicate, duplicate])
    outcome = engine.propose("Create a demo note", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.CLARIFICATION
    assert outcome.error is not None and "Duplicate" in outcome.error


def test_forward_dependency_rejected() -> None:
    bad = action(proposed("system.battery", {}, depends_on=[2]), proposed("system.memory", {}))
    engine, _ = planner([bad, bad])
    outcome = engine.propose("Check battery", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.CLARIFICATION
    assert outcome.error is not None and "earlier step" in outcome.error


def test_unsupported_and_chat_and_clarification_kinds() -> None:
    engine, _ = planner([reply(kind="unsupported", message="No tool for that.")])
    assert engine.propose("Do something odd", ALL_CATEGORIES).kind is PlanKind.UNSUPPORTED

    engine, _ = planner([reply(kind="chat", message="Hello!")])
    outcome = engine.propose("Hello Sunday", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.CHAT
    assert outcome.message == "Hello!"

    engine, _ = planner([reply(kind="clarification", message="Which app?")])
    assert engine.propose("Open it", ALL_CATEGORIES).kind is PlanKind.CLARIFICATION


def test_empty_response_is_repaired() -> None:
    engine, provider = planner(["", action(proposed("system.battery", {}))])
    outcome = engine.propose("Check battery", ALL_CATEGORIES)
    assert outcome.plan is not None
    assert len(provider.requests) == 2


def test_prompt_contains_only_selected_tool_catalog() -> None:
    engine, provider = planner([reply(kind="chat", message="ok")])
    engine.propose("Open Calculator", [ToolCategory.APPLICATIONS])
    prompt = "\n".join(message.content for message in provider.requests[0].messages)
    assert "app.open" in prompt
    assert "note.create" not in prompt
    assert "system.battery" not in prompt


def test_mock_provider_returns_valid_structured_reply() -> None:
    engine = StructuredPlanner(MockProvider(), Settings(provider="mock"), build_default_registry())
    outcome = engine.propose("Hello Sunday", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.CHAT
    assert outcome.message
