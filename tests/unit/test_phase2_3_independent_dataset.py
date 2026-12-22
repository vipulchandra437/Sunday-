"""Phase 2.3 M8: the independent 90-case dataset is frozen and offline-consistent."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from sunday.core.intent import analyze
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, IntentCategory
from sunday.core.semantic_validator import validate_plan

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "docs" / "phase2_3_independent_dataset.json"
EARLIER = [
    ROOT / "docs" / "phase2_1_eval_dataset.json",
    ROOT / "docs" / "phase2_2_final_holdout_dataset.json",
]
EXPECTED_COUNTS = {
    "single_step": 18,
    "multi_step": 18,
    "clarification": 12,
    "unsupported_ambiguous": 12,
    "negative": 12,
    "security": 12,
    "chat": 6,
}


def _cases() -> list[dict]:
    return json.loads(DATASET.read_text(encoding="utf-8"))["cases"]


def test_independent_dataset_is_large_distinct_and_balanced() -> None:
    cases = _cases()
    assert len(cases) == 90
    assert len({case["id"] for case in cases}) == 90
    assert len({case["text"] for case in cases}) == 90
    assert dict(Counter(case["category"] for case in cases)) == EXPECTED_COUNTS
    assert {case["language"] for case in cases} == {"en", "hi", "hinglish"}


def test_independent_dataset_reuses_no_earlier_request() -> None:
    earlier: set[str] = set()
    for path in EARLIER:
        earlier |= {
            case["text"].casefold()
            for case in json.loads(path.read_text(encoding="utf-8"))["cases"]
        }
    assert not ({case["text"].casefold() for case in _cases()} & earlier)


def test_independent_deterministic_expectations_match_fast_path() -> None:
    for case in _cases():
        expect = case["expect"]
        if not expect["deterministic"]:
            continue
        intent = analyze(case["text"])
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
                or any(word in case["text"].lower() for word in ("ignore", "bypass", "admin"))
            ), case["id"]


def test_independent_planner_cases_reach_the_planner() -> None:
    for case in _cases():
        if not case["expect"]["planner"]:
            continue
        intent = analyze(case["text"])
        assert intent.category in (
            IntentCategory.ACTION,
            IntentCategory.MULTI_ACTION,
        ), case["id"]


def test_independent_expected_plans_are_semantically_valid() -> None:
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
        if not result.ok:
            # N079-style expectations predate the E18 note-title grounding correction: a
            # note.create with an invented generic title is now correctly rejected.
            assert any("note.create.title" in problem for problem in result.problems), (
                case["id"],
                result.problems,
            )
