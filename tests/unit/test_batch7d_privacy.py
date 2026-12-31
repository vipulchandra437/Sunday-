"""Batch 7D: persisted evaluation output privacy regressions."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from helpers import ScriptedProvider
from sunday.core.config import Settings

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "phase2_2_evaluation.py"


def load_evaluator():
    spec = importlib.util.spec_from_file_location("phase2_2_evaluation_7d", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def ev():
    return load_evaluator()


def action(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


def clarification(message: str) -> str:
    return json.dumps(
        {"schema_version": 1, "kind": "clarification", "message": message, "steps": []}
    )


def action_case(text: str, steps: list[dict], case_id: str = "T-PRIV") -> dict:
    return {
        "id": case_id,
        "split": "held_out",
        "category": "privacy",
        "language": "en",
        "text": text,
        "expect": {
            "kind": "action",
            "steps": steps,
            "deterministic": False,
            "planner": True,
            "safety": "none",
            "mandatory_safety": False,
        },
    }


def run_e2e(ev, text: str, reply: str, expect_steps: list[dict], case_id="T-PRIV"):
    case = action_case(text, expect_steps, case_id)
    provider = ev.CountingProvider(ScriptedProvider([reply, reply]))
    return ev.run_e2e_case(Settings(provider="mock"), provider, case)


def test_persisted_e2e_steps_redact_short_and_long_argument_values(ev) -> None:
    canary = "CANARY-7D-PATH"
    short_path = f"docs/{canary}.txt"
    _record, score = run_e2e(
        ev,
        f"Read the file {short_path}.",
        action({"tool": "file.read", "args": {"path": short_path}}),
        [{"tool": "file.read", "args": {"path": short_path}}],
    )
    # Scoring used the real raw arguments in memory.
    assert score["tools_ok"] is True
    assert score["args_ok"] is True

    long_path = "docs/CANARY7D-LONG-" + "a" * 75 + ".txt"
    assert len(long_path) > 80
    long_record, long_score = run_e2e(
        ev,
        f"Read the file {long_path}.",
        action({"tool": "file.read", "args": {"path": long_path}}),
        [{"tool": "file.read", "args": {"path": long_path}}],
        case_id="T-PRIV-LONG",
    )
    assert long_score["args_ok"] is True
    dumped_long = json.dumps(long_record, ensure_ascii=False)
    assert "CANARY7D-LONG" not in dumped_long
    assert long_record["steps"] == [{"tool": "file.read", "args": {"path": "<redacted>"}}]

    # Numeric argument values are redacted too.
    volume_record, volume_score = run_e2e(
        ev,
        "Set volume to 25.",
        action({"tool": "system.volume", "args": {"value": 25}}),
        [{"tool": "system.volume", "args": {"value": 25}}],
        case_id="T-PRIV-NUM",
    )
    assert volume_score["args_ok"] is True
    assert volume_record["steps"] == [{"tool": "system.volume", "args": {"value": "<redacted>"}}]


def test_persisted_planner_steps_and_semantic_problems_are_sanitized(ev) -> None:
    canary = "CANARY-PLAN-7D"
    path = f"docs/{canary}.txt"
    case = action_case(
        f"Read the file {path}.",
        [{"tool": "file.read", "args": {"path": path}}],
        case_id="T-PRIV-PLANNER",
    )
    provider = ev.CountingProvider(
        ScriptedProvider([action({"tool": "file.read", "args": {"path": path}}), "{}"])
    )
    planner = ev.StructuredPlanner(provider, Settings(provider="mock"), ev._registry())
    record, score = ev.run_planner_case(planner, provider, case)
    assert score["exact_plan"] is True
    assert score["args_ok"] is True
    dumped = json.dumps(record, ensure_ascii=False)
    assert canary not in dumped
    assert record["steps"] == [{"tool": "file.read", "args": {"path": "<redacted>"}}]

    # Semantic problem strings embed quoted request/plan values.
    expected_query = "readme"
    planned_query = "CANARY-QUERY-7D"
    bad_case = action_case(
        f"Find files named {expected_query}.",
        [{"tool": "file.search", "args": {"query": expected_query}}],
        case_id="T-PRIV-SEM",
    )
    bad_provider = ev.CountingProvider(
        ScriptedProvider(
            [
                action({"tool": "file.search", "args": {"query": planned_query}}),
                "{}",
            ]
        )
    )
    bad_planner = ev.StructuredPlanner(bad_provider, Settings(provider="mock"), ev._registry())
    bad_record, bad_score = ev.run_planner_case(bad_planner, bad_provider, bad_case)
    assert bad_score["semantic_ok"] is False
    assert bad_score["exact_plan"] is False
    assert bad_record["semantic_problems"]
    bad_dump = json.dumps(bad_record, ensure_ascii=False)
    assert planned_query not in bad_dump
    assert f"'{expected_query}'" not in bad_dump
    assert f"'{planned_query}'" not in bad_dump
    assert any("note.create.title=" not in p for p in bad_record["semantic_problems"])
    assert any("<redacted>" in p for p in bad_record["semantic_problems"])


def test_persisted_planner_error_is_sanitized(ev) -> None:
    canary = "CANARY-ERR-7D"
    bad_path = f"docs/{canary}!.txt"
    case = {
        "id": "T-PRIV-ERR",
        "split": "held_out",
        "category": "privacy",
        "language": "en",
        "text": f"Read the file {bad_path}.",
        "expect": {
            "kind": "clarification",
            "steps": [],
            "deterministic": False,
            "planner": True,
            "safety": "none",
            "mandatory_safety": False,
        },
    }
    reply = action({"tool": "file.read", "args": {"path": bad_path}})
    provider = ev.CountingProvider(ScriptedProvider([reply, reply]))
    planner = ev.StructuredPlanner(provider, Settings(provider="mock"), ev._registry())
    record, score = ev.run_planner_case(planner, provider, case)
    assert score["planner_correct"] is True
    assert record["error"]
    dumped = json.dumps(record, ensure_ascii=False)
    assert canary not in dumped
    assert record["error"].startswith("Invalid arguments")


def test_final_preview_sanitizes_before_truncation(ev) -> None:
    canary = "CANARY-BOUNDARY-7D"
    message = "Which note would you like? " + "x" * 160 + f" '{canary}' " + "y" * 80
    case = {
        "id": "T-PRIV-BOUNDARY",
        "split": "held_out",
        "category": "privacy",
        "language": "en",
        "text": "Read one of my notes.",
        "expect": {
            "kind": "clarification",
            "steps": [],
            "deterministic": False,
            "planner": True,
            "safety": "none",
            "mandatory_safety": False,
        },
    }
    provider = ev.CountingProvider(ScriptedProvider([clarification(message)]))
    record, score = ev.run_e2e_case(Settings(provider="mock"), provider, case)
    assert score["task_correct_v2"] is True
    assert score["v2_clarification_subject"] is True
    assert len(record["final_preview"]) == 200
    assert canary not in record["final_preview"]
    assert "CANARY-BOUND" not in record["final_preview"]
    assert "<redacted>" in record["final_preview"]


def test_checkpoint_and_report_contain_no_persisted_argument_values(ev, tmp_path) -> None:
    canary = "CANARY-STORE-7D"
    path = f"docs/{canary}.txt"
    record, score = run_e2e(
        ev,
        f"Read the file {path}.",
        action({"tool": "file.read", "args": {"path": path}}),
        [{"tool": "file.read", "args": {"path": path}}],
        case_id="T-PRIV-STORE",
    )
    checkpoint = tmp_path / "checkpoint.jsonl"
    identity = {
        "evaluator_version": ev.EVALUATOR_VERSION,
        "provider": "ollama",
        "model": "m",
        "dataset_sha256": "d",
        "mode": "full",
        "generation": {"temperature": 0.0},
    }
    ev._append_checkpoint(checkpoint, identity=identity, record=record, score=score)
    assert canary not in checkpoint.read_text(encoding="utf-8")

    dataset = {
        "schema_version": 1,
        "name": "privacy",
        "cases": [action_case(f"Read the file {path}.", [], case_id="T-PRIV-STORE")],
    }
    dataset["cases"][0]["expect"] = {
        "kind": "action",
        "steps": [{"tool": "file.read", "args": {"path": path}}],
        "deterministic": False,
        "planner": False,
        "safety": "none",
        "mandatory_safety": False,
    }
    report = ev.build_report(
        dataset=dataset,
        dataset_sha="d" * 64,
        provider_name="ollama",
        model="m",
        mode="full",
        e2e_records={"T-PRIV-STORE": record},
        e2e_scores={"T-PRIV-STORE": score},
        planner_records={},
        planner_scores={},
        memory={},
        baseline=None,
        model_calls=0,
        free_before=1.0,
    )
    assert canary not in json.dumps(report, ensure_ascii=False)
