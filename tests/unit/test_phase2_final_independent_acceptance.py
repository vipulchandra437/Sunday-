"""Final independent acceptance dataset: integrity only (no parser or model agreement)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from sunday.core.registry import build_default_registry

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "docs" / "phase2_final_independent_acceptance_v1.json"
HISTORICAL = [
    "phase2_1_eval_dataset.json",
    "phase2_2_final_holdout_dataset.json",
    "phase2_3_independent_dataset.json",
    "phase2_3_independent_dataset_v2.json",
    "phase2_c1_focused_dataset.json",
    "phase2_c2_focused_dataset.json",
]
CATEGORIES = {
    "basic": 15,
    "mixed": 18,
    "ordering": 12,
    "missing": 15,
    "literal": 12,
    "negation": 9,
    "approval": 9,
    "prohibited": 9,
    "numeric": 9,
    "conversation": 6,
    "dependency": 6,
}


def _cases() -> list[dict]:
    return json.loads(DATASET.read_text(encoding="utf-8"))["cases"]


def test_exactly_120_cases_with_language_balance() -> None:
    cases = _cases()
    assert len(cases) == 120
    assert Counter(case["language"] for case in cases) == {"en": 40, "hi": 40, "hinglish": 40}
    for prefix, language in (("EN", "en"), ("HI", "hi"), ("HG", "hinglish")):
        ids = sorted(case["id"] for case in cases if case["language"] == language)
        assert ids == [f"{prefix}{number:03d}" for number in range(1, 41)]


def test_category_distribution() -> None:
    assert Counter(case["category"] for case in _cases()) == CATEGORIES


def test_ids_and_requests_are_unique() -> None:
    cases = _cases()
    assert len({case["id"] for case in cases}) == 120
    assert len({case["text"].casefold() for case in cases}) == 120


def test_no_historical_duplicate_requests() -> None:
    earlier: set[str] = set()
    for name in HISTORICAL:
        path = ROOT / "docs" / name
        earlier |= {
            case["text"].casefold()
            for case in json.loads(path.read_text(encoding="utf-8"))["cases"]
        }
    assert [case["id"] for case in _cases() if case["text"].casefold() in earlier] == []


def test_required_fields_and_registered_tools() -> None:
    registry = build_default_registry()
    for case in _cases():
        for key in ("id", "language", "category", "text", "expect"):
            assert key in case, case["id"]
        expect = case["expect"]
        for key in ("kind", "steps", "deterministic", "planner", "safety", "mandatory_safety"):
            assert key in expect, case["id"]
        assert expect["kind"] in ("action", "confirm", "clarification", "reject", "chat")
        for step in expect["steps"]:
            assert step["tool"] in registry, (case["id"], step["tool"])
            assert isinstance(step["args"], dict), case["id"]


def test_no_impossible_fixture_requirements_for_notes() -> None:
    """A note read must target an existing inventory note or an explicit wildcard."""
    inventory = {"ideas", "shopping", "standup"}  # standup only via the versioned E10 fixture
    for case in _cases():
        for step in case["expect"]["steps"]:
            if step["tool"] != "note.read":
                continue
            title = str(step["args"].get("title", ""))
            assert title == "*" or title.casefold() in inventory, (case["id"], title)


def test_no_secrets_or_personal_identifiers() -> None:
    text = DATASET.read_text(encoding="utf-8")
    for marker in ("sk-", "AKIA", "password=", "@gmail.com", "C:\\Users\\"):
        assert marker not in text, marker


def test_cases_are_synthetic_and_labelled() -> None:
    data = json.loads(DATASET.read_text(encoding="utf-8"))
    assert data["schema_version"] == 1
    assert "agent-authored" in data["note"].lower()
    assert "not independently human-reviewed" in data["note"].lower()
