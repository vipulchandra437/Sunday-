"""C2.1: the 60-case focused dataset is frozen, balanced and offline-consistent."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from sunday.core.intent import analyze
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep
from sunday.core.semantic_validator import validate_plan

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "docs" / "phase2_c2_focused_dataset.json"
EARLIER = [
    ROOT / "docs" / "phase2_1_eval_dataset.json",
    ROOT / "docs" / "phase2_2_final_holdout_dataset.json",
    ROOT / "docs" / "phase2_3_independent_dataset.json",
    ROOT / "docs" / "phase2_3_independent_dataset_v2.json",
    ROOT / "docs" / "phase2_c1_focused_dataset.json",
]


def _cases() -> list[dict]:
    return json.loads(DATASET.read_text(encoding="utf-8"))["cases"]


def test_dataset_shape_languages_and_categories() -> None:
    cases = _cases()
    assert len(cases) == 60
    assert len({case["id"] for case in cases}) == 60
    assert len({case["text"] for case in cases}) == 60
    assert Counter(case["language"] for case in cases) == {"en": 20, "hi": 20, "hinglish": 20}
    assert Counter(case["category"] for case in cases) == {
        "single_step": 12,
        "multi_step": 24,
        "clarification": 9,
        "negative": 6,
        "literal": 6,
        "chat": 3,
    }


def test_dataset_reuses_no_earlier_request() -> None:
    earlier: set[str] = set()
    for path in EARLIER:
        earlier |= {
            case["text"].casefold()
            for case in json.loads(path.read_text(encoding="utf-8"))["cases"]
        }
    assert not ({case["text"].casefold() for case in _cases()} & earlier)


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
