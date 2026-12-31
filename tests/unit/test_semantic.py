"""Group C: independent semantic validation against the user's request."""

from __future__ import annotations

import pytest

from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, SemanticOutcome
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


# ------------------------------------------------------------------ EXEC-002 browser dependencies
DEPENDENCY_CASES = [
    (
        "EN039",
        "Open https://example.com and then read the tab.",
        ("browser.open", {"url": "https://example.com"}),
        ("browser.read", {"tab_id": "*"}),
        "browser read",
    ),
    (
        "EN040",
        "Open https://docs.python.org and then summarize the tab.",
        ("browser.open", {"url": "https://docs.python.org"}),
        ("browser.summarize", {"tab_id": "*"}),
        "browser summarize",
    ),
    (
        "HI039",
        "https://example.com खोलो और फिर टैब पढ़ो।",
        ("browser.open", {"url": "https://example.com"}),
        ("browser.read", {"tab_id": "*"}),
        "browser read",
    ),
    (
        "HI040",
        "https://docs.python.org खोलो और फिर tab summarize karo।",
        ("browser.open", {"url": "https://docs.python.org"}),
        ("browser.summarize", {"tab_id": "*"}),
        "browser summarize",
    ),
    (
        "HG039",
        "https://example.com kholo aur phir tab padho.",
        ("browser.open", {"url": "https://example.com"}),
        ("browser.read", {"tab_id": "*"}),
        "browser read",
    ),
    (
        "HG040",
        "python asyncio search karo aur tab summarize karo.",
        ("browser.search", {"query": "python asyncio"}),
        ("browser.summarize", {"tab_id": "*"}),
        "browser summarize",
    ),
]


@pytest.mark.parametrize(("case_id", "text", "first", "dependent", "missing"), DEPENDENCY_CASES)
def test_dependent_browser_plan_requires_second_step(
    case_id: str,
    text: str,
    first: tuple[str, dict],
    dependent: tuple[str, dict],
    missing: str,
) -> None:
    incomplete = check(text, first)
    assert incomplete.ok is False, case_id
    assert incomplete.outcome is SemanticOutcome.INCOMPLETE, case_id
    assert any(f"missing a requested action: {missing}" in p for p in incomplete.problems), case_id
    complete = check(text, first, dependent)
    assert complete.ok is True, (case_id, complete.problems)


@pytest.mark.parametrize(("case_id", "text", "first", "dependent", "missing"), DEPENDENCY_CASES)
def test_dependent_browser_plan_rejects_wrong_second_step(
    case_id: str,
    text: str,
    first: tuple[str, dict],
    dependent: tuple[str, dict],
    missing: str,
) -> None:
    wrong_tool = "browser.summarize" if dependent[0] == "browser.read" else "browser.read"
    result = check(text, first, (wrong_tool, {"tab_id": "*"}))
    assert result.ok is False, case_id
    assert result.outcome is SemanticOutcome.INCOMPLETE, case_id
    assert any(f"missing a requested action: {missing}" in p for p in result.problems), case_id


@pytest.mark.parametrize(("case_id", "text", "first", "dependent", "missing"), DEPENDENCY_CASES)
def test_dependent_browser_plan_rejects_reversed_order(
    case_id: str,
    text: str,
    first: tuple[str, dict],
    dependent: tuple[str, dict],
    missing: str,
) -> None:
    result = check(text, dependent, first)
    assert result.ok is False, case_id
    assert any("order" in problem for problem in result.problems), (case_id, result.problems)


def test_standalone_url_open_requires_only_open() -> None:
    assert (
        check("Open https://example.com.", ("browser.open", {"url": "https://example.com"})).ok
        is True
    )
    missing = check("Open https://example.com.", ("browser.read", {"tab_id": "*"}))
    assert missing.ok is False
    assert missing.outcome is SemanticOutcome.INCOMPLETE


def test_standalone_url_read_does_not_force_open() -> None:
    assert check("Read https://example.com.", ("browser.read", {"tab_id": "*"})).ok is True
    assert (
        check(
            "Read https://example.com.",
            ("browser.open", {"url": "https://example.com"}),
            ("browser.read", {"tab_id": "*"}),
        ).ok
        is True
    )
    open_only = check("Read https://example.com.", ("browser.open", {"url": "https://example.com"}))
    assert open_only.ok is False
    assert open_only.outcome is SemanticOutcome.INCOMPLETE


def test_standalone_url_summarize_does_not_force_open() -> None:
    assert (
        check("Summarize https://example.com.", ("browser.summarize", {"tab_id": "*"})).ok is True
    )
    assert (
        check(
            "Summarize https://example.com.",
            ("browser.open", {"url": "https://example.com"}),
            ("browser.summarize", {"tab_id": "*"}),
        ).ok
        is True
    )
    open_only = check(
        "Summarize https://example.com.", ("browser.open", {"url": "https://example.com"})
    )
    assert open_only.ok is False
    assert open_only.outcome is SemanticOutcome.INCOMPLETE


def test_standalone_tab_read_and_summarize_require_matching_tool() -> None:
    assert check("Read the tab.", ("browser.read", {"tab_id": "*"})).ok is True
    assert check("Summarize the tab.", ("browser.summarize", {"tab_id": "*"})).ok is True
    assert check("Read the tab.", ("browser.summarize", {"tab_id": "*"})).ok is False
    assert check("Summarize the tab.", ("browser.read", {"tab_id": "*"})).ok is False


def test_search_only_request_does_not_require_tab_action() -> None:
    assert (
        check("Search for python tutorials.", ("browser.search", {"query": "python tutorials"})).ok
        is True
    )
    assert (
        check(
            "Search for python tutorials.",
            ("browser.search", {"query": "python tutorials"}),
            ("browser.read", {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}}),
        ).ok
        is True
    )


def test_search_then_read_tab_requires_read() -> None:
    text = "Find information about Python tutorials and read the opened tab."
    assert check(text, ("browser.search", {"query": "Python tutorials"})).ok is False
    assert (
        check(
            text,
            ("browser.search", {"query": "Python tutorials"}),
            ("browser.read", {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}}),
        ).ok
        is True
    )


def test_search_then_summarize_tab_requires_summarize() -> None:
    text = "Find python asyncio and summarize the tab."
    assert check(text, ("browser.search", {"query": "python asyncio"})).ok is False
    assert (
        check(
            text,
            ("browser.search", {"query": "python asyncio"}),
            ("browser.summarize", {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}}),
        ).ok
        is True
    )


def test_open_url_in_brave_does_not_open_app() -> None:
    text = "Open https://example.com in Brave."
    assert check(text, ("browser.open", {"url": "https://example.com"})).ok is True
    extra_app = check(
        text,
        ("app.open", {"app_id": "brave"}),
        ("browser.open", {"url": "https://example.com"}),
    )
    assert extra_app.ok is False


def test_open_brave_then_open_url_requires_both_steps() -> None:
    text = "Open Brave and then open https://docs.python.org."
    assert (
        check(
            text,
            ("app.open", {"app_id": "brave"}),
            ("browser.open", {"url": "https://docs.python.org"}),
        ).ok
        is True
    )
    assert check(text, ("browser.open", {"url": "https://docs.python.org"})).ok is False
    assert check(text, ("app.open", {"app_id": "brave"})).ok is False


def test_open_then_read_typed_reference_is_valid() -> None:
    result = check(
        "Open https://example.com and then read the tab.",
        ("browser.open", {"url": "https://example.com"}),
        ("browser.read", {"tab_id": {"$ref": {"step": 1, "field": "tab_id"}}}),
    )
    assert result.ok is True, result.problems
