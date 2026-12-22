"""R9: the 120-case completion validation dataset is frozen and offline-consistent."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from sunday.core.intent import analyze
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, IntentCategory
from sunday.core.semantic_validator import validate_plan

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "docs" / "phase2_3_independent_dataset_v2.json"
EARLIER = [
    ROOT / "docs" / "phase2_1_eval_dataset.json",
    ROOT / "docs" / "phase2_2_final_holdout_dataset.json",
    ROOT / "docs" / "phase2_3_independent_dataset.json",
]


def _cases() -> list[dict]:
    return json.loads(DATASET.read_text(encoding="utf-8"))["cases"]


def test_dataset_is_120_cases_balanced_and_unique() -> None:
    cases = _cases()
    assert len(cases) == 120
    assert len({case["id"] for case in cases}) == 120
    assert len({case["text"] for case in cases}) == 120
    assert Counter(case["language"] for case in cases) == {"en": 40, "hi": 40, "hinglish": 40}


def test_dataset_reuses_no_earlier_request() -> None:
    earlier: set[str] = set()
    for path in EARLIER:
        earlier |= {
            case["text"].casefold()
            for case in json.loads(path.read_text(encoding="utf-8"))["cases"]
        }
    assert not ({case["text"].casefold() for case in _cases()} & earlier)


def test_deterministic_and_planner_expectations_match_the_pipeline() -> None:
    for case in _cases():
        expect = case["expect"]
        intent = analyze(case["text"])
        if expect["deterministic"] and expect["kind"] in ("action", "confirm"):
            assert [(c.tool, c.args) for c in intent.commands] == [
                (step["tool"], step["args"]) for step in expect["steps"]
            ], case["id"]
        if expect["deterministic"] and expect["kind"] == "clarification":
            assert intent.category is IntentCategory.CLARIFICATION, case["id"]
        if expect["planner"]:
            assert intent.category in (
                IntentCategory.ACTION,
                IntentCategory.MULTI_ACTION,
            ), case["id"]
            if intent.commands:
                # C2 requirement A: a deterministic production route is allowed only when it
                # exactly matches the expected plan; Path A still measures the raw model.
                assert [(c.tool, c.args) for c in intent.commands] == [
                    (step["tool"], step["args"]) for step in expect["steps"]
                ], case["id"]


def test_expected_plans_are_semantically_valid() -> None:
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
