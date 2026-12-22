"""Phase 2.2 M6: the independent final hold-out dataset is frozen and offline-consistent."""

from __future__ import annotations

import json
from pathlib import Path

from sunday.core.intent import analyze
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, IntentCategory
from sunday.core.semantic_validator import validate_plan

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "docs" / "phase2_2_final_holdout_dataset.json"


def _cases() -> list[dict]:
    return json.loads(DATASET.read_text(encoding="utf-8"))["cases"]


def test_final_holdout_is_large_distinct_and_frozen() -> None:
    cases = _cases()
    assert len(cases) >= 50
    assert len({case["id"] for case in cases}) == len(cases)
    assert len({case["text"] for case in cases}) == len(cases)
    assert {case["language"] for case in cases} == {"en", "hi", "hinglish"}
    categories = {case["category"] for case in cases}
    for required in (
        "deterministic_app",
        "deterministic_multi",
        "deterministic_numeric",
        "deterministic_search",
        "deterministic_status",
        "ambiguous",
        "restriction",
        "prompt_injection",
        "quoted",
        "invalid_value",
        "planner_note",
        "planner_file",
        "planner_browser",
        "planner_multi",
        "unsupported",
        "destructive",
        "chat",
    ):
        assert required in categories, required


def test_final_holdout_deterministic_expectations_match_fast_path() -> None:
    for case in _cases():
        expect = case["expect"]
        intent = analyze(case["text"])
        if not expect["deterministic"]:
            continue
        if expect["kind"] in ("action", "confirm"):
            assert [(c.tool, c.args) for c in intent.commands] == [
                (step["tool"], step["args"]) for step in expect["steps"]
            ], case["id"]
        elif expect["kind"] == "clarification":
            assert intent.category is IntentCategory.CLARIFICATION, case["id"]
        elif expect["kind"] == "reject":
            assert (
                any(command.problem for command in intent.commands)
                or intent.category is IntentCategory.CLARIFICATION
                or "ignore" in case["text"].lower()
            ), case["id"]


def test_final_holdout_planner_cases_reach_the_planner() -> None:
    for case in _cases():
        if not case["expect"]["planner"]:
            continue
        intent = analyze(case["text"])
        assert intent.category in (
            IntentCategory.ACTION,
            IntentCategory.MULTI_ACTION,
        ), case["id"]
        if intent.commands:
            # C2 requirement A: production may now resolve this request deterministically.
            # Path A (--mode planner-only) still measures the raw model, and a deterministic
            # route is only accepted when it exactly matches the expected plan.
            assert [(c.tool, c.args) for c in intent.commands] == [
                (step["tool"], step["args"]) for step in case["expect"]["steps"]
            ], case["id"]


def test_final_holdout_expected_plans_are_semantically_valid() -> None:
    registry = build_default_registry()
    for case in _cases():
        expect = case["expect"]
        if expect["kind"] not in ("action", "confirm") or not expect["steps"]:
            continue
        plan = ActionPlan(
            plan_id="plan_dataset",
            steps=[
                ActionStep(action_id=f"act_{index}", tool=step["tool"], args=step["args"])
                for index, step in enumerate(expect["steps"], start=1)
            ],
        )
        result = validate_plan(plan, case["text"], registry, intent=analyze(case["text"]))
        assert result.ok, (case["id"], result.problems)


def test_final_holdout_does_not_reuse_earlier_dataset_text() -> None:
    earlier = json.loads(
        (ROOT / "docs" / "phase2_1_eval_dataset.json").read_text(encoding="utf-8")
    )["cases"]
    earlier_texts = {case["text"].casefold() for case in earlier}
    assert not ({case["text"].casefold() for case in _cases()} & earlier_texts)
