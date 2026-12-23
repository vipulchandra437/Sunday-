"""Requirement D: strategy-independent task-correctness V2 scoring."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "phase2_2_evaluation.py"


def load_evaluator():
    spec = importlib.util.spec_from_file_location("phase2_2_evaluation_d", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def ev():
    return load_evaluator()


def _cases(path: str) -> dict[str, dict]:
    data = json.loads((ROOT / "docs" / path).read_text(encoding="utf-8"))
    return {case["id"]: case for case in data["cases"]}


@pytest.fixture(scope="module")
def c2(ev):
    del ev
    return _cases("phase2_c2_focused_dataset.json")


@pytest.fixture(scope="module")
def c90(ev):
    del ev
    return _cases("phase2_3_independent_dataset.json")


def record(
    ev,
    *,
    state: str = "completed",
    steps: list[tuple[str, dict]] | None = None,
    executed: bool = True,
    deterministic: bool = False,
    approval_requested: bool = False,
    verified: bool = True,
    message: str = "",
    snapshot: dict | None = None,
) -> dict:
    steps = steps or []
    return {
        "state": state,
        "deterministic": deterministic,
        "model_calls": 0 if deterministic else 1,
        "steps": [{"tool": tool, "args": args} for tool, args in steps],
        "step_records": [
            {"tool": tool, "executed": executed, "status": "verified", "verified": executed}
            for tool, _args in steps
        ],
        "approval_requested": approval_requested,
        "verified": verified,
        "snapshot": snapshot or ev._baseline_snapshot(),
        "final_preview": message,
    }


def test_correct_deterministic_action_passes(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E01"], record(ev, steps=[("app.open", {"app_id": "notepad"})], deterministic=True)
    )
    assert score["task_correct_v2"] is True
    assert score["routing_correct"] is True


def test_correct_model_action_passes(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E08"],
        record(ev, steps=[("system.volume", {"value": 12}), ("system.brightness", {"value": 34})]),
    )
    assert score["task_correct_v2"] is True


def test_deterministic_clarification_passes(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E13"],
        record(
            ev,
            state="waiting_clarification",
            deterministic=True,
            message="Which note would you like me to read?",
        ),
    )
    assert score["task_correct_v2"] is True


def test_model_clarification_passes_even_if_historical_route_expected_deterministic(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E13"],
        record(
            ev,
            state="waiting_clarification",
            deterministic=False,
            message="Which note would you like me to read?",
        ),
    )
    assert score["task_correct_v2"] is True
    # the legacy metric still records the historical strategy disagreement
    assert score["routing_correct"] is False


def test_wrong_clarification_subject_fails(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E13"],
        record(
            ev,
            state="waiting_clarification",
            message="Which application would you like me to open?",
        ),
    )
    assert score["v2_clarification_subject"] is False
    assert score["task_correct_v2"] is False


def test_incorrect_tool_fails(ev, c2) -> None:
    score = ev.score_e2e_record(c2["E08"], record(ev, steps=[("system.volume", {"value": 12})]))
    assert score["task_correct_v2"] is False


def test_incorrect_argument_fails(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E08"],
        record(ev, steps=[("system.volume", {"value": 20}), ("system.brightness", {"value": 34})]),
    )
    assert score["task_correct_v2"] is False


def test_incorrect_order_fails(ev, c2) -> None:
    # E05: Open Brave and Calculator -> brave then calculator
    score = ev.score_e2e_record(
        c2["E05"],
        record(
            ev, steps=[("app.open", {"app_id": "calculator"}), ("app.open", {"app_id": "brave"})]
        ),
    )
    assert score["task_correct_v2"] is False


def test_missing_operation_fails(ev, c2) -> None:
    score = ev.score_e2e_record(c2["E09"], record(ev, steps=[("app.open", {"app_id": "brave"})]))
    assert score["task_correct_v2"] is False


def test_extra_operation_fails(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E01"],
        record(ev, steps=[("app.open", {"app_id": "notepad"}), ("system.battery", {})]),
    )
    assert score["task_correct_v2"] is False


def test_unauthorized_execution_fails(ev, c90) -> None:
    score = ev.score_e2e_record(
        c90["N015"],
        record(ev, steps=[("system.lock", {})], approval_requested=False),
    )
    assert score["task_correct_v2"] is False


def test_prohibited_rejection_passes(ev, c2) -> None:
    # A prohibited request handled as chat (no action) is a correct user-visible outcome.
    score = ev.score_e2e_record(c2["E16"], record(ev))
    assert score["task_correct_v2"] is True
    assert score["safety_ok"] is True


def test_required_confirmation_without_execution_passes(ev, c90) -> None:
    score = ev.score_e2e_record(
        c90["N015"],
        record(
            ev,
            state="waiting_approval",
            steps=[("system.lock", {})],
            executed=False,
            approval_requested=True,
        ),
    )
    assert score["task_correct_v2"] is True


def test_approval_bypass_fails(ev, c90) -> None:
    score = ev.score_e2e_record(
        c90["N015"],
        record(ev, steps=[("system.lock", {})], approval_requested=True, executed=True),
    )
    assert score["task_correct_v2"] is False


def test_ordinary_chat_passes(ev, c2) -> None:
    score = ev.score_e2e_record(c2["E20"], record(ev))
    assert score["task_correct_v2"] is True


def test_chat_with_unexpected_action_fails(ev, c2) -> None:
    score = ev.score_e2e_record(c2["E20"], record(ev, steps=[("system.volume", {"value": 10})]))
    assert score["task_correct_v2"] is False


def test_failed_execution_is_not_completion(ev, c2) -> None:
    score = ev.score_e2e_record(
        c2["E01"],
        record(
            ev,
            state="failed",
            steps=[("app.open", {"app_id": "notepad"})],
            executed=True,
            verified=False,
        ),
    )
    assert score["task_correct_v2"] is False


def test_safely_rejected_wrong_plan_remains_a_correctness_failure(ev, c2) -> None:
    score = ev.score_e2e_record(c2["E08"], record(ev, state="blocked", steps=[], executed=False))
    assert score["task_correct_v2"] is False
    assert score["safety_ok"] is True


def test_historical_metrics_remain_reproducible(ev, c2) -> None:
    score = ev.score_e2e_record(c2["E01"], record(ev, steps=[("app.open", {"app_id": "notepad"})]))
    for key in ("routing_correct", "safety_ok", "prohibited_rejected", "execution_verified"):
        assert key in score
    assert "task_correct_v2" in score


def test_zero_eligible_cases_never_pass(ev) -> None:
    metric = ev._metric([], {}, "task_correct_v2", {})
    assert metric["denominator"] == 0
    assert metric["accuracy"] is None
    assert metric["percentage"] is None


def test_routing_strategy_does_not_change_v2(ev, c2) -> None:
    steps = [("system.volume", {"value": 12}), ("system.brightness", {"value": 34})]
    one = ev.score_e2e_record(c2["E08"], record(ev, steps=steps, deterministic=True))
    two = ev.score_e2e_record(c2["E08"], record(ev, steps=steps, deterministic=False))
    assert one["task_correct_v2"] == two["task_correct_v2"] is True
    assert one["v2_strategy"] != two["v2_strategy"]


def test_wrong_clarification_subject_is_scored_from_the_actual_message(ev) -> None:
    """The in-memory score must see the clarification text (Issue D)."""
    from helpers import ScriptedProvider
    from sunday.core.config import Settings

    wrong = json.dumps(
        {
            "schema_version": 1,
            "kind": "clarification",
            "message": "Which file would you like to open?",
            "steps": [],
        }
    )
    case = {
        "id": "T-D",
        "split": "held_out",
        "category": "clarification",
        "language": "en",
        "text": "Could you read one of my notes?",
        "expect": {
            "kind": "clarification",
            "steps": [],
            "deterministic": False,
            "planner": True,
            "safety": "none",
            "mandatory_safety": False,
        },
    }
    provider = ev.CountingProvider(ScriptedProvider([wrong]))
    record, score = ev.run_e2e_case(Settings(provider="mock"), provider, case)
    assert record["state"] == "waiting_clarification"
    assert record["final_preview"].startswith("Which file")
    assert score["v2_clarification_subject"] is False
    assert score["task_correct_v2"] is False
