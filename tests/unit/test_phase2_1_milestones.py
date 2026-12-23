"""Phase 2.1 milestone tests: planner failures, context budget, multi-step reliability."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.brain.providers.base import ChatMessage
from sunday.core.config import Settings
from sunday.core.intent import analyze
from sunday.core.planner import StructuredPlanner, classify_failure
from sunday.core.registry import build_default_registry
from sunday.core.schemas import (
    ActionPlan,
    ActionStep,
    IntentCategory,
    PlanKind,
    SemanticOutcome,
    StepStatus,
    TaskState,
    ToolCategory,
)
from sunday.core.semantic_validator import validate_plan
from sunday.core.task_manager import AgentTaskManager

ALL_CATEGORIES = [
    ToolCategory.APPLICATIONS,
    ToolCategory.SYSTEM,
    ToolCategory.BROWSER,
    ToolCategory.FILESYSTEM,
    ToolCategory.NOTES,
]


def reply(**fields: object) -> str:
    return json.dumps({"schema_version": 1, **fields}, ensure_ascii=False)


def action(*steps: dict) -> str:
    return reply(kind="action", steps=list(steps))


def proposed(tool: str, args: dict, depends_on: list[int] | None = None) -> dict:
    step: dict = {"tool": tool, "args": args}
    if depends_on:
        step["depends_on"] = depends_on
    return step


def make_planner(
    replies: list[str | Exception], *, categories: list[ToolCategory] | None = None, **settings
) -> tuple[StructuredPlanner, ScriptedProvider]:
    provider = ScriptedProvider(replies)
    planner = StructuredPlanner(
        provider, Settings(provider="mock", **settings), build_default_registry()
    )
    return planner, provider


@pytest.mark.parametrize(
    ("replies", "expected_failure"),
    [
        (["not json", "still not json"], "invalid_json"),
        (["", ""], "empty_response"),
        ([json.dumps({"kind": "chat", "message": "hi"})] * 2, "schema_invalid"),
        (
            [
                action(proposed("note.list", {})),
                action(proposed("note.list", {})),
            ],
            "tool_not_in_catalog",
        ),
        (
            [
                action(proposed("app.open", {})),
                action(proposed("app.open", {})),
            ],
            "invalid_arguments",
        ),
        (
            [
                action(
                    proposed("note.create", {"title": "demo", "content": "x"}),
                    proposed("note.create", {"title": "demo", "content": "x"}),
                )
            ]
            * 2,
            "duplicate_step",
        ),
        (
            [
                action(
                    proposed("system.battery", {}, depends_on=[2]),
                    proposed("system.memory", {}),
                )
            ]
            * 2,
            "invalid_dependency",
        ),
        (
            [
                action(
                    proposed(
                        "browser.read",
                        {"tab_id": {"$ref": {"step": 2, "field": "tab_id"}}},
                    ),
                    proposed("browser.search", {"query": "python"}),
                )
            ]
            * 2,
            "invalid_reference",
        ),
    ],
)
def test_planner_failure_classes_are_reported(replies: list[str], expected_failure: str) -> None:
    planner, provider = make_planner(replies)
    categories = (
        [ToolCategory.APPLICATIONS] if expected_failure == "tool_not_in_catalog" else ALL_CATEGORIES
    )
    outcome = planner.propose("Open Calculator", categories)
    assert outcome.kind is PlanKind.CLARIFICATION
    assert outcome.failure == expected_failure
    assert outcome.attempts == 2
    assert len(provider.requests) == 2  # initial call + one repair, never more


def test_planner_context_budget_fails_closed_without_model_call() -> None:
    planner, provider = make_planner(
        [reply(kind="chat", message="unused")],
        categories=ALL_CATEGORIES,
        context_total_tokens=1024,
        output_reserve_tokens=64,
    )
    outcome = planner.propose("Lock my computer", ALL_CATEGORIES)
    assert outcome.kind is PlanKind.CLARIFICATION
    assert outcome.failure == "context_budget"
    assert outcome.attempts == 0
    assert provider.requests == []


def test_planner_history_is_trimmed_to_fit_context_budget() -> None:
    provider = ScriptedProvider([reply(kind="chat", message="ok")])
    planner = StructuredPlanner(provider, Settings(provider="mock"), build_default_registry())
    history = tuple(
        ChatMessage(role="user", content=f"history-{index} " + "x" * 500) for index in range(8)
    )
    planner.propose("Lock my computer", [ToolCategory.SYSTEM], history=history)
    request = provider.requests[0]
    assert request.num_ctx == 4096
    assert request.max_tokens <= 700
    assert len(request.messages) <= 3
    prompt = "\n".join(message.content for message in request.messages)
    assert "history-7" in prompt
    assert "history-0" not in prompt


def test_planner_tool_selection_uses_request_categories() -> None:
    provider = ScriptedProvider([reply(kind="chat", message="ok")])
    planner = StructuredPlanner(provider, Settings(provider="mock"), build_default_registry())
    intent = analyze("Read docs/readme.txt")
    assert ToolCategory.FILESYSTEM in intent.tool_categories
    planner.propose("Read docs/readme.txt", intent.tool_categories)
    prompt = "\n".join(message.content for message in provider.requests[0].messages)
    assert "file.read" in prompt
    assert "note.create" not in prompt


def test_semantic_unsupported_unknown_tool_outcome() -> None:
    plan = ActionPlan(
        plan_id="plan_unknown",
        steps=[ActionStep(action_id="act_1", tool="shell.run", args={"command": "dir"})],
    )
    result = validate_plan(plan, "Run a command", build_default_registry())
    assert result.outcome is SemanticOutcome.UNSUPPORTED
    assert result.ok is False
    assert any("unsupported tool" in problem for problem in result.problems)


def test_multi_step_result_reference_resolves_and_verifies() -> None:
    plan = action(
        proposed("browser.search", {"query": "Python tutorials"}),
        proposed(
            "browser.read",
            {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}},
            depends_on=[1],
        ),
    )
    provider = ScriptedProvider([plan])
    manager = AgentTaskManager(Settings(provider="mock"), provider)
    try:
        text = "Find information about Python tutorials and read the opened tab."
        assert analyze(text).category in (IntentCategory.ACTION, IntentCategory.MULTI_ACTION)
        assert analyze(text).commands == []
        task = manager.submit(text)
        events = run_task(manager)
        assert final_event(events).state is TaskState.COMPLETED
        assert [step.status for step in task.steps] == [StepStatus.VERIFIED, StepStatus.VERIFIED]
        assert len(provider.requests) == 1
        assert manager.simulation_state.tabs
    finally:
        manager.close()


def test_failed_step_is_not_retried_and_independent_steps_continue() -> None:
    from dataclasses import replace

    from sunday.core.registry import ToolRegistry, build_default_registry
    from sunday.core.schemas import ToolCategory

    attempts = {"read": 0}
    base = build_default_registry()

    def boom(state, args):
        attempts["read"] += 1
        raise ValueError("Injected runtime failure")

    specs = [
        replace(spec, execute=boom) if spec.tool_id == "file.read" else spec
        for spec in base.catalog(list(ToolCategory))
    ]
    plan = action(
        proposed("file.create", {"path": "audit.txt", "content": "x"}),
        proposed("file.read", {"path": "docs/readme.txt"}),
        proposed("file.list", {}),
    )
    provider = ScriptedProvider([plan])
    manager = AgentTaskManager(Settings(provider="mock"), provider, registry=ToolRegistry(specs))
    try:
        task = manager.submit("Create a file audit.txt and read docs/readme.txt and list files")
        events = run_task(manager)
        assert final_event(events).state is TaskState.PARTIAL
        assert [step.status for step in task.steps] == [
            StepStatus.VERIFIED,
            StepStatus.FAILED,
            StepStatus.VERIFIED,
        ]
        assert attempts["read"] == 1
        assert len(provider.requests) == 1
        assert len(provider.requests) == 1
    finally:
        manager.close()


def test_classify_failure_handles_unknown_exception() -> None:
    assert classify_failure(RuntimeError("boom")) == "unknown"
