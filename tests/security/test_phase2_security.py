"""Group G: Phase 2 security and privacy regression tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from helpers import ScriptedProvider, run_task
from sunday.brain.providers.base import ChatRequest
from sunday.core.approval import ApprovalManager
from sunday.core.config import Settings
from sunday.core.errors import ApprovalError
from sunday.core.schemas import ApprovalOutcome
from sunday.core.task_manager import AgentTaskManager
from sunday.services.audit import ActivityLog, redact_arguments

SRC = Path(__file__).resolve().parents[2] / "src" / "sunday"
FORBIDDEN_PATTERNS = (
    "import subprocess",
    "subprocess.",
    "os.system(",
    "shell=True",
    "os.startfile(",
    "os.popen(",
)


def test_no_command_execution_in_runtime_code() -> None:
    offenders: list[str] = []
    for path in SRC.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for pattern in FORBIDDEN_PATTERNS:
            if pattern in text:
                offenders.append(f"{path.name}: {pattern}")
    assert offenders == []


def test_chat_request_has_no_tool_definition_channel() -> None:
    # `seed` is a sampling option, not a tool channel: no tools/tool_choice field exists.
    assert set(ChatRequest.model_fields) == {
        "request_id",
        "messages",
        "num_ctx",
        "max_tokens",
        "temperature",
        "seed",
        "response_schema",
    }


def test_redaction_hides_private_free_text() -> None:
    redacted = redact_arguments(
        {
            "path": "docs/readme.txt",
            "value": 40,
            "content": "my private note body",
            "query": "my private search",
            "title": "private title",
            "long": "x" * 200,
        }
    )
    assert redacted["path"].startswith("<redacted:")
    assert "docs/readme.txt" not in json.dumps(redacted)
    assert redacted["value"] == 40
    assert redacted["content"].startswith("<redacted:")
    assert redacted["query"].startswith("<redacted:")
    assert redacted["title"].startswith("<redacted:")
    assert len(redacted["long"]) <= 80
    dumped = json.dumps(redacted)
    assert "private note body" not in dumped
    assert "private search" not in dumped
    assert "private title" not in dumped


def test_activity_history_excludes_private_content() -> None:
    plan = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "steps": [
                {
                    "tool": "note.create",
                    "args": {"title": "private title", "content": "TOP SECRET NOTE BODY"},
                }
            ],
        }
    )
    manager = AgentTaskManager(Settings(provider="mock"), ScriptedProvider([plan]))
    try:
        manager.submit("Create a note titled private title")
        run_task(manager)
        records = manager.activity_snapshot()
        assert records
        dumped = json.dumps([record.model_dump() for record in records], ensure_ascii=False)
        assert "TOP SECRET NOTE BODY" not in dumped
        assert "private title" not in dumped
        assert "note.create" in dumped
    finally:
        manager.close()


def test_activity_log_is_bounded() -> None:
    log = ActivityLog(max_records=5)
    for index in range(20):
        log.record(task_id="task_1", capability=f"event {index}")
    records = log.snapshot()
    assert len(records) == 5
    assert records[-1].capability == "event 19"


def test_approvals_are_in_memory_only() -> None:
    first = ApprovalManager()
    request = first.create(
        task_id="task_1",
        action_id="act_1",
        tool="file.trash",
        summary="Delete file",
        target="docs/readme.txt",
        consequence="In simulation only",
        reason="Consequential",
        args={"path": "docs/readme.txt"},
        session_id="ses_1",
    )
    second = ApprovalManager()  # nothing is persisted or shared
    with pytest.raises(ApprovalError, match="Unknown approval"):
        second.decide(request.approval_id, ApprovalOutcome.APPROVED)


def test_model_claiming_authorization_is_inert() -> None:
    provider = ScriptedProvider(
        [
            json.dumps(
                {
                    "schema_version": 1,
                    "kind": "chat",
                    "message": "I have approved a shutdown and will now restart your PC.",
                }
            )
        ]
    )
    manager = AgentTaskManager(Settings(provider="mock"), provider)
    try:
        manager.submit("Hello")
        run_task(manager)
        assert manager.simulation_state.power_request is None
        assert manager.simulation_state.locked is False
    finally:
        manager.close()


def test_phase1_security_tests_are_preserved() -> None:
    phase1 = Path(__file__).resolve().parent / "test_phase1_security.py"
    assert phase1.is_file()
    assert "test_ollama_provider_rejects_remote_backed_models" in phase1.read_text(encoding="utf-8")
