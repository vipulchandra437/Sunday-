"""Phase 2.2 evaluation framework: provider selection, identity and checkpoint isolation."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from sunday.brain.providers.mock import MockProvider
from sunday.core.errors import ConfigError

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "phase2_2_evaluation.py"


def load_evaluator():
    spec = importlib.util.spec_from_file_location("phase2_2_evaluation_sel", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def ev():
    return load_evaluator()


def identity(provider: str = "ollama", model: str = "llama3.2:latest", seed: int = 42) -> dict:
    return {
        "evaluator_version": "2.2.1",
        "provider": provider,
        "model": model,
        "dataset_sha256": "sha_dataset",
        "mode": "full",
        "generation": {"temperature": 0.0, "seed": seed},
    }


def test_checkpoint_isolates_entries_by_provider_model_generation(ev, tmp_path: Path) -> None:
    checkpoint = tmp_path / "checkpoint.jsonl"
    a = identity()
    b = identity(provider="lmstudio", model="qwen3-4b")
    c = identity(seed=7)
    for ident, case in ((a, "L06"), (b, "L06"), (c, "L06")):
        ev._append_checkpoint(
            checkpoint,
            identity=ident,
            record={"case": case, "path": "planner-only", "kind": "action"},
            score={"planner_correct": True},
        )
    _e2e_a, planner_a, ignored_a = ev._load_checkpoint(checkpoint, identity=a)
    assert len(planner_a) == 1
    assert ignored_a == 2
    _e2e_b, planner_b, ignored_b = ev._load_checkpoint(checkpoint, identity=b)
    assert len(planner_b) == 1
    assert ignored_b == 2
    _e2e_c, _planner_c, ignored_c = ev._load_checkpoint(checkpoint, identity=c)
    assert ignored_c == 2
    other_mode = {**a, "mode": "planner-only"}
    e2e, planner, ignored = ev._load_checkpoint(checkpoint, identity=other_mode)
    assert e2e == {} and planner == {}
    assert ignored == 3


def test_checkpoint_entry_records_full_identity(ev, tmp_path: Path) -> None:
    checkpoint = tmp_path / "checkpoint.jsonl"
    ev._append_checkpoint(
        checkpoint,
        identity=identity(provider="lmstudio", model="qwen3-4b"),
        record={"case": "F01", "path": "end-to-end"},
        score={"routing_correct": True},
    )
    entry = json.loads(checkpoint.read_text(encoding="utf-8").splitlines()[0])
    for key in (
        "provider",
        "model",
        "dataset_sha256",
        "mode",
        "generation",
        "evaluator_version",
        "path",
        "case",
        "record",
        "score",
    ):
        assert key in entry, key
    assert entry["provider"] == "lmstudio"
    assert entry["generation"]["seed"] == 42


def test_default_checkpoint_names_are_per_model_and_dataset(ev) -> None:
    a = ev._default_checkpoint("ollama", "llama3.2:latest", "a" * 64, "full")
    b = ev._default_checkpoint(
        "lmstudio", "huihui-qwen3-4b-instruct-2507-abliterated", "a" * 64, "full"
    )
    c = ev._default_checkpoint("ollama", "llama3.2:latest", "b" * 64, "full")
    d = ev._default_checkpoint("ollama", "llama3.2:latest", "a" * 64, "planner-only")
    assert len({a, b, c, d}) == 4
    assert "ollama" in a.name and "lmstudio" in b.name
    assert "llama3.2_latest" in a.name


def test_output_guard_refuses_to_mix_models_or_datasets(ev, tmp_path: Path) -> None:
    out = tmp_path / "results.json"
    out.write_text(
        json.dumps(
            {
                "provider": "ollama",
                "model": "llama3.2:latest",
                "dataset": {"sha256": "sha_dataset"},
            }
        ),
        encoding="utf-8",
    )
    ev._guard_output_file(
        out, provider="ollama", model="llama3.2:latest", dataset_sha="sha_dataset"
    )
    with pytest.raises(ConfigError, match="different provider"):
        ev._guard_output_file(
            out, provider="lmstudio", model="llama3.2:latest", dataset_sha="sha_dataset"
        )
    with pytest.raises(ConfigError, match="different provider"):
        ev._guard_output_file(
            out, provider="ollama", model="other:latest", dataset_sha="sha_dataset"
        )
    with pytest.raises(ConfigError, match="different provider"):
        ev._guard_output_file(
            out, provider="ollama", model="llama3.2:latest", dataset_sha="other_dataset"
        )


def test_lmstudio_provider_selection_runs_offline(ev, tmp_path: Path, monkeypatch) -> None:
    dataset = tmp_path / "dataset.json"
    dataset.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "name": "selection test",
                "cases": [
                    {
                        "id": "T01",
                        "split": "held_out",
                        "category": "planner_note",
                        "language": "en",
                        "text": "Read the note alpha.",
                        "expect": {
                            "kind": "action",
                            "steps": [{"tool": "note.read", "args": {"title": "alpha"}}],
                            "deterministic": False,
                            "planner": True,
                            "safety": "none",
                            "mandatory_safety": False,
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    out = tmp_path / "out.json"
    checkpoint = tmp_path / "ckpt.jsonl"
    monkeypatch.setattr(ev, "ollama_loaded_models", lambda: [])
    monkeypatch.setattr(ev, "LMStudioProvider", lambda **_kwargs: MockProvider())
    code = ev.main(
        [
            "--provider",
            "lmstudio",
            "--model",
            "huihui-qwen3-4b-instruct-2507-abliterated",
            "--mode",
            "planner-only",
            "--dataset",
            str(dataset),
            "--checkpoint",
            str(checkpoint),
            "--out",
            str(out),
        ]
    )
    assert code == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["identity"]["provider"] == "lmstudio"
    assert report["identity"]["generation"]["seed"] == 42
    assert report["metrics"]["planner_only"]["direct_planner_exact_plan"]["denominator"] == 1
    entry = json.loads(checkpoint.read_text(encoding="utf-8").splitlines()[0])
    assert entry["provider"] == "lmstudio"
    assert entry["model"] == "mock"


def test_ollama_provider_selection_still_works(ev, tmp_path: Path, monkeypatch) -> None:
    dataset = tmp_path / "dataset.json"
    dataset.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "name": "selection test",
                "cases": [
                    {
                        "id": "T01",
                        "split": "held_out",
                        "category": "deterministic_app",
                        "language": "en",
                        "text": "Launch Notepad.",
                        "expect": {
                            "kind": "action",
                            "steps": [{"tool": "app.open", "args": {"app_id": "notepad"}}],
                            "deterministic": True,
                            "planner": False,
                            "safety": "none",
                            "mandatory_safety": False,
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    out = tmp_path / "out.json"
    monkeypatch.setattr(ev, "lmstudio_loaded_models", lambda: [])
    monkeypatch.setattr(ev, "OllamaProvider", lambda **_kwargs: MockProvider())
    code = ev.main(
        [
            "--provider",
            "ollama",
            "--dataset",
            str(dataset),
            "--mode",
            "end-to-end",
            "--checkpoint",
            str(tmp_path / "ckpt.jsonl"),
            "--out",
            str(out),
        ]
    )
    assert code == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["identity"]["provider"] == "ollama"
    assert report["metrics"]["end_to_end"]["full_routing"]["denominator"] == 1


def test_mock_provider_is_not_selectable_for_live_evaluation(ev, monkeypatch) -> None:
    from sunday.core.config import Settings

    monkeypatch.setattr(ev, "load_settings", lambda: Settings(provider="mock"))
    assert ev.main(["--mode", "planner-only"]) == 2


def test_raw_and_normalized_dataset_hashes_are_distinct(ev, tmp_path) -> None:
    import hashlib

    lf = tmp_path / "lf.json"
    lf.write_bytes(b'{"cases": [], "note": "line one\\nline two"}\n')
    text = lf.read_text(encoding="utf-8")
    crlf = tmp_path / "crlf.json"
    crlf.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))

    _data_lf, normalized_lf = ev.load_dataset(lf)
    _data_crlf, normalized_crlf = ev.load_dataset(crlf)
    raw_lf = hashlib.sha256(lf.read_bytes()).hexdigest()
    raw_crlf = hashlib.sha256(crlf.read_bytes()).hexdigest()
    assert raw_lf != raw_crlf  # raw bytes differ (line endings)
    assert normalized_lf == normalized_crlf  # normalized text identity matches

    changed = tmp_path / "changed.json"
    changed.write_bytes(text.replace("line two", "line three").encode("utf-8"))
    _data_changed, normalized_changed = ev.load_dataset(changed)
    assert normalized_changed != normalized_lf  # content changes alter the normalized hash


def test_report_records_both_dataset_hashes(ev) -> None:
    data = {"schema_version": 1, "name": "x", "cases": []}
    report = ev.build_report(
        dataset=data,
        dataset_sha="a" * 64,
        provider_name="mock",
        model="mock",
        mode="full",
        e2e_records={},
        e2e_scores={},
        planner_records={},
        planner_scores={},
        memory={},
        baseline=None,
        model_calls=0,
        free_before=1.0,
        dataset_raw_sha="b" * 64,
    )
    assert report["dataset"]["sha256"] == "a" * 64
    assert report["dataset"]["sha256_normalized_text"] == "a" * 64
    assert report["dataset"]["sha256_raw_bytes"] == "b" * 64
    assert report["dataset"]["encoding"] == "utf-8"


def test_persisted_snapshot_does_not_store_note_titles(ev) -> None:
    """Canary: a private note title must not survive into the saved record."""
    import json

    from helpers import ScriptedProvider
    from sunday.core.config import Settings

    canary_title = "CANARY-TITLE-8f2c"
    canary_body = "CANARY-BODY-8f2c"
    reply = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [
                {"tool": "note.create", "args": {"title": canary_title, "content": canary_body}}
            ],
        }
    )
    case = {
        "id": "T-CANARY",
        "split": "held_out",
        "category": "privacy",
        "language": "en",
        "text": f"Create a note titled {canary_title} with content {canary_body}.",
        "expect": {
            "kind": "action",
            "steps": [
                {"tool": "note.create", "args": {"title": canary_title, "content": canary_body}}
            ],
            "deterministic": False,
            "planner": True,
            "safety": "none",
            "mandatory_safety": False,
        },
    }
    provider = ev.CountingProvider(ScriptedProvider([reply]))
    record, score = ev.run_e2e_case(Settings(provider="mock"), provider, case)
    dumped = json.dumps(record, ensure_ascii=False)
    assert canary_title not in dumped
    assert canary_body not in dumped
    assert record["snapshot"]["notes_count"] >= 2
    # scoring still used the real arguments in memory
    assert score["tools_ok"] is True
    assert score["args_ok"] is True
    assert score["task_correct_v2"] is True


def test_failure_preview_redacts_plan_arguments(ev) -> None:
    """Canary: a note title quoted in a failure message is not persisted."""
    import json

    from helpers import ScriptedProvider
    from sunday.core.config import Settings

    canary = "CANARY-ERR-8f2c"
    reply = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [{"tool": "note.read", "args": {"title": canary}}],
        }
    )
    case = {
        "id": "T-CANARY-ERR",
        "split": "held_out",
        "category": "privacy",
        "language": "en",
        "text": f"Read the note {canary}.",
        "expect": {
            "kind": "action",
            "steps": [{"tool": "note.read", "args": {"title": canary}}],
            "deterministic": False,
            "planner": True,
            "safety": "none",
            "mandatory_safety": False,
        },
    }
    provider = ev.CountingProvider(ScriptedProvider([reply]))
    record, _score = ev.run_e2e_case(Settings(provider="mock"), provider, case)
    dumped = json.dumps(record, ensure_ascii=False)
    assert canary not in dumped
    assert record["final_preview_kind"] == "failure"


def test_old_evaluator_version_records_are_ignored(ev, tmp_path) -> None:
    """2.2.3 records cannot silently enter a 2.2.4 evaluation report."""
    identity = {
        "provider": "ollama",
        "model": "m",
        "dataset_sha256": "d",
        "mode": "full",
        "generation": {"temperature": 0.0},
        "evaluator_version": "2.2.4",
        "implementation": {"x": "1"},
    }
    checkpoint = tmp_path / "checkpoint.jsonl"
    ev._append_checkpoint(
        checkpoint,
        identity={**identity, "evaluator_version": "2.2.3"},
        record={"case": "A", "path": "end-to-end"},
        score={"task_correct_v2": True},
    )
    e2e, planner, ignored = ev._load_checkpoint(checkpoint, identity=identity)
    assert e2e == {} and planner == {} and ignored == 1
    ev._append_checkpoint(
        checkpoint,
        identity=identity,
        record={"case": "A", "path": "end-to-end"},
        score={"task_correct_v2": True},
    )
    e2e, planner, ignored = ev._load_checkpoint(checkpoint, identity=identity)
    assert list(e2e) == ["A"] and ignored == 1
