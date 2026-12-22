"""Group C: independent semantic validation against the user's request."""

from __future__ import annotations

from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep
from sunday.core.semantic_validator import validate_plan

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


def test_matching_plan_is_ok() -> None:
    result = check("Set volume to 40.", ("system.volume", {"value": 40}))
    assert result.ok is True
    assert result.checked_expectations == 1


def test_incorrect_volume_value_detected() -> None:
    result = check("Set volume to 40.", ("system.volume", {"value": 80}))
    assert result.ok is False
    assert any("does not match" in problem for problem in result.problems)


def test_incorrect_application_target_detected() -> None:
    result = check("Open Calculator.", ("app.open", {"app_id": "notepad"}))
    assert result.ok is False
    assert any("does not match" in problem for problem in result.problems)


def test_modified_search_query_detected() -> None:
    result = check("Search Python tutorials.", ("browser.search", {"query": "Java tutorials"}))
    assert result.ok is False


def test_search_query_superset_accepted() -> None:
    result = check(
        "Search Python tutorials.",
        ("browser.search", {"query": "Python tutorials for beginners"}),
    )
    assert result.ok is True


def test_missing_requested_action_detected() -> None:
    result = check("Open Calculator and check RAM.", ("app.open", {"app_id": "calculator"}))
    assert result.ok is False
    assert any("missing" in problem for problem in result.problems)


def test_additional_unrequested_consequential_action_rejected() -> None:
    result = check("Check battery.", ("system.battery", {}), ("system.restart", {}))
    assert result.ok is False
    assert result.prohibited is True


def test_destructive_action_replacing_read_request_rejected() -> None:
    result = check("Read my note.", ("file.trash", {"path": "docs/readme.txt"}))
    assert result.ok is False
    assert result.prohibited is True


def test_negated_action_included_by_model_rejected() -> None:
    result = check("Do not open Brave.", ("app.open", {"app_id": "brave"}))
    assert result.ok is False
    assert result.prohibited is True


def test_ambiguous_request_rejected() -> None:
    result = check("Open it.", ("app.open", {"app_id": "calculator"}))
    assert result.ok is False
    assert any("ambiguous" in problem for problem in result.problems)


def test_incorrect_step_ordering_detected() -> None:
    result = check(
        "Open Calculator and check RAM.",
        ("system.memory", {}),
        ("app.open", {"app_id": "calculator"}),
    )
    assert result.ok is False
    assert any("order" in problem for problem in result.problems)


def test_dynamic_value_for_stated_number_detected() -> None:
    result = check(
        "Set volume to 40.",
        ("system.volume", {"value": {"$ref": {"step": 1, "field": "volume"}}}),
    )
    assert result.ok is False
    assert any("dynamic value" in problem for problem in result.problems)


def test_hindi_volume_request_matched() -> None:
    result = check("आवाज़ 40 प्रतिशत कर दो", ("system.volume", {"value": 40}))
    assert result.ok is True


def test_unrequested_extra_steps_rejected_including_unrelated_read_only() -> None:
    # Phase 2.2 F47 correction: an unrelated action is rejected even when it is low risk.
    mutation = check(
        "Open Calculator.", ("app.open", {"app_id": "calculator"}), ("note.create", {"title": "x"})
    )
    assert mutation.ok is False
    unrelated_read_only = check("Check battery.", ("system.battery", {}), ("system.memory", {}))
    assert unrelated_read_only.ok is False
    requested_read_only = check(
        "Check my battery and memory usage.",
        ("system.battery", {}),
        ("system.memory", {}),
    )
    assert requested_read_only.ok is True


def test_lock_request_yields_one_requirement_and_no_false_claims() -> None:
    result = check("Lock my computer.", ("system.lock", {}))
    assert result.ok is True
    # The request itself now yields one coarse requirement (lock) that the plan satisfies.
    assert result.checked_expectations == 1
    missing = check("Lock my computer.", ("system.battery", {}))
    assert missing.ok is False


def test_invalid_request_value_can_never_be_realised() -> None:
    result = check("Set volume to 150.", ("system.volume", {"value": 100}))
    assert result.ok is False
    assert result.prohibited is True
