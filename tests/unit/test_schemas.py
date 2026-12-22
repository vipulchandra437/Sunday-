"""M1 contracts: strict, bounded, and never trusted from the model."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from sunday.core.schemas import (
    ActionPlan,
    ActionStep,
    AgentEvent,
    PlannerResponse,
    ProposedStep,
    canonical_args_hash,
    forbidden_trust_fields,
    new_id,
)


def step(tool: str = "app.open", args: dict | None = None, depends_on: list[int] | None = None):
    return ProposedStep(
        tool=tool,
        args=args if args is not None else {"app_id": "calculator"},
        depends_on=depends_on or [],
    )


def test_proposed_step_rejects_unknown_top_level_field() -> None:
    with pytest.raises(ValidationError):
        ProposedStep(tool="app.open", args={}, action_id="act_model_made")


def test_proposed_step_rejects_trusted_fields_in_args() -> None:
    with pytest.raises(ValidationError):
        step(args={"app_id": "calculator", "approved": True})


def test_proposed_step_rejects_nested_trusted_fields() -> None:
    with pytest.raises(ValidationError):
        step(args={"app_id": "calculator", "meta": {"permission_granted": True}})


def test_forbidden_trust_fields_reports_paths() -> None:
    found = forbidden_trust_fields({"a": [{"trusted": True}], "b": {"elevated": 1}})
    assert found == ["$.a[0].trusted", "$.b.elevated"]


def test_proposed_step_rejects_oversized_strings_and_deep_nesting() -> None:
    with pytest.raises(ValidationError):
        step(args={"app_id": "calculator", "blob": "x" * 501})
    deep: object = "leaf"
    for _ in range(6):
        deep = {"n": deep}
    with pytest.raises(ValidationError):
        step(args={"app_id": "calculator", "deep": deep})


@pytest.mark.parametrize(
    "ref",
    [
        {"step": 0, "field": "path"},
        {"step": 9, "field": "path"},
        {"step": 1, "field": "Path!"},
        {"step": 1},
    ],
)
def test_invalid_result_references_rejected(ref: dict) -> None:
    with pytest.raises(ValidationError):
        step(args={"app_id": "calculator", "x": {"$ref": ref}})


def test_result_reference_must_be_alone_in_its_object() -> None:
    with pytest.raises(ValidationError):
        step(args={"app_id": "calculator", "x": {"$ref": {"step": 1, "field": "path"}, "y": 1}})


def test_planner_response_kind_rules() -> None:
    with pytest.raises(ValidationError):
        PlannerResponse.model_validate({"schema_version": 1, "kind": "action"})
    with pytest.raises(ValidationError):
        PlannerResponse.model_validate(
            {
                "schema_version": 1,
                "kind": "chat",
                "message": "hi",
                "steps": [{"tool": "app.open", "args": {"app_id": "calculator"}}],
            }
        )
    with pytest.raises(ValidationError):
        PlannerResponse.model_validate({"schema_version": 1, "kind": "chat"})
    response = PlannerResponse.model_validate(
        {"schema_version": 1, "kind": "chat", "message": "Hello!"}
    )
    assert response.steps == []


def test_planner_response_is_strict_and_versioned() -> None:
    with pytest.raises(ValidationError):
        PlannerResponse.model_validate({"schema_version": "1", "kind": "chat", "message": "hi"})
    with pytest.raises(ValidationError):
        PlannerResponse.model_validate({"schema_version": 2, "kind": "chat", "message": "hi"})
    with pytest.raises(ValidationError):
        PlannerResponse.model_validate(
            {"schema_version": 1, "kind": "chat", "message": "hi", "trusted": True}
        )


def test_planner_response_step_limit() -> None:
    steps = [{"tool": "app.open", "args": {"app_id": "calculator"}} for _ in range(6)]
    with pytest.raises(ValidationError):
        PlannerResponse.model_validate({"schema_version": 1, "kind": "action", "steps": steps})


def test_action_plan_rejects_duplicate_ids_and_forward_dependencies() -> None:
    first = ActionStep(action_id="act_1", tool="app.open", args={"app_id": "calculator"})
    with pytest.raises(ValidationError):
        ActionPlan(plan_id="plan_1", steps=[first, first])
    forward = ActionStep(action_id="act_2", tool="system.memory", args={}, depends_on=["act_9"])
    with pytest.raises(ValidationError):
        ActionPlan(plan_id="plan_1", steps=[forward])


def test_action_plan_accepts_ordered_dependencies() -> None:
    first = ActionStep(action_id="act_1", tool="app.open", args={"app_id": "brave"})
    second = ActionStep(
        action_id="act_2", tool="browser.search", args={"query": "python"}, depends_on=["act_1"]
    )
    plan = ActionPlan(plan_id="plan_1", steps=[first, second])
    assert plan.steps[1].depends_on == ["act_1"]


def test_new_id_is_runtime_generated_and_unique() -> None:
    ids = {new_id("task") for _ in range(200)}
    assert len(ids) == 200
    assert all(value.startswith("task_") and len(value) == len("task_") + 16 for value in ids)


def test_canonical_args_hash_is_order_independent_and_stable() -> None:
    left = canonical_args_hash({"app_id": "brave", "value": 40})
    right = canonical_args_hash({"value": 40, "app_id": "brave"})
    assert left == right
    assert len(left) == 64
    assert left != canonical_args_hash({"app_id": "brave", "value": 41})


def test_agent_event_kind_is_bounded() -> None:
    event = AgentEvent(task_id="task_1", generation=1, kind="final", message="done")
    assert event.state is None
    with pytest.raises(ValidationError):
        AgentEvent(task_id="task_1", generation=1, kind="executed")
