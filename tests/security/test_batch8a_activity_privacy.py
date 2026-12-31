"""Batch 8A / SEC-006: activity history and streamed activity events stay structural."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.schemas import ApprovalOutcome, ApprovalRequest, TaskState
from sunday.core.task_manager import AgentTaskManager
from sunday.services.audit import redact_arguments
from sunday.tools.base import Note, SimulationState, VirtualFile


def action(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


def run_scripted(
    text: str,
    reply: str,
    *,
    state: SimulationState | None = None,
    approve: ApprovalOutcome | None = None,
):
    state = state if state is not None else SimulationState()
    manager = AgentTaskManager(Settings(provider="mock"), ScriptedProvider([reply]), state=state)
    calls: list[tuple[str, object]] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append((step.tool, resolved_args))
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    manager.submit(text)
    events = run_task(manager, approve=approve)
    final = final_event(events)
    records = manager.activity_snapshot()
    manager.close()
    return final, events, records, calls


def assert_no_private_canaries(
    records, events, canaries: tuple[str, ...], *, allowed_approval: bool = False
) -> None:
    history = json.dumps([record.model_dump() for record in records], ensure_ascii=False)
    activity_events = json.dumps(
        [event.model_dump() for event in events if event.kind == "activity"],
        ensure_ascii=False,
    )
    other_events = json.dumps(
        [
            event.model_dump()
            for event in events
            if event.kind != "approval" or not allowed_approval
        ],
        ensure_ascii=False,
    )
    for canary in canaries:
        assert canary not in history, canary
        assert canary not in activity_events, canary
        assert canary not in other_events, canary
    for record in records:
        assert "(" not in record.capability, record.capability


def test_activity_and_streamed_events_do_not_retain_file_path() -> None:
    canary = "CANARY8A-FILE-PATH"
    path = f"docs/{canary}.txt"
    state = SimulationState()
    state.files[path] = VirtualFile(path, "synthetic fixture content")
    reply = action({"tool": "file.read", "args": {"path": path}})
    final, events, records, calls = run_scripted(f"Read the file {path}.", reply, state=state)
    assert final.state is TaskState.COMPLETED
    assert calls == [("file.read", {"path": path})]
    assert records
    assert all(record.capability in ("file.read", "task finished") for record in records)
    assert_no_private_canaries(records, events, (canary, path))


def test_activity_and_streamed_events_do_not_retain_url_or_query() -> None:
    canary_path = "CANARY8A-URL-PATH"
    canary_query = "CANARY8A-URL-QUERY"
    url = f"https://example.com/{canary_path}?token={canary_query}"
    reply = action({"tool": "browser.open", "args": {"url": url}})
    final, events, records, calls = run_scripted(f"Open {url}.", reply)
    assert final.state is TaskState.COMPLETED
    assert calls == [("browser.open", {"url": url})]
    assert records
    assert all(record.capability in ("browser.open", "task finished") for record in records)
    assert_no_private_canaries(records, events, (canary_path, canary_query, url))


def test_activity_and_streamed_events_do_not_retain_note_title_or_payload() -> None:
    title = "CANARY8A-NOTE-TITLE"
    payload = "CANARY8A-NOTE-PAYLOAD"
    reply = action({"tool": "note.create", "args": {"title": title, "content": payload}})
    final, events, records, calls = run_scripted(
        f"Create a note titled {title} with content {payload}.", reply
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("note.create", {"title": title, "content": payload})]
    assert records
    assert all(record.capability in ("note.create", "task finished") for record in records)
    assert_no_private_canaries(records, events, (title, payload))


def test_activity_and_streamed_events_do_not_retain_note_read_title() -> None:
    title = "CANARY8A-ALPHA"
    state = SimulationState()
    state.notes[title] = Note(title, "synthetic fixture content")
    reply = action({"tool": "note.read", "args": {"title": title}})
    final, events, records, calls = run_scripted(f"Read the note {title}.", reply, state=state)
    assert final.state is TaskState.COMPLETED
    assert calls == [("note.read", {"title": title})]
    assert records
    assert all(record.capability in ("note.read", "task finished") for record in records)
    assert_no_private_canaries(records, events, (title,))


def test_activity_and_streamed_events_do_not_retain_search_query() -> None:
    query = "CANARY8A-SEARCH-QUERY"
    reply = action({"tool": "browser.search", "args": {"query": query}})
    final, events, records, calls = run_scripted(f"Search for {query}.", reply)
    assert final.state is TaskState.COMPLETED
    assert calls == [("browser.search", {"query": query})]
    assert records
    assert all(record.capability in ("browser.search", "task finished") for record in records)
    assert_no_private_canaries(records, events, (query,))


def test_activity_and_streamed_events_do_not_retain_file_search_query() -> None:
    query = "CANARY8A-FILE-QUERY"
    reply = action({"tool": "file.search", "args": {"query": query}})
    final, events, records, calls = run_scripted(f"Find files named {query}.", reply)
    assert final.state is TaskState.COMPLETED
    assert calls == [("file.search", {"query": query})]
    assert records
    assert all(record.capability in ("file.search", "task finished") for record in records)
    assert_no_private_canaries(records, events, (query,))


def test_approval_dialog_request_keeps_exact_target_while_activity_does_not() -> None:
    canary = "CANARY8A-DELETE-PATH"
    path = f"docs/{canary}.txt"
    state = SimulationState()
    state.files[path] = VirtualFile(path, "synthetic fixture content")
    reply = action({"tool": "file.trash", "args": {"path": path}})
    final, events, records, calls = run_scripted(
        f"Delete the file {path}.",
        reply,
        state=state,
        approve=ApprovalOutcome.DENIED,
    )
    assert final.state is TaskState.BLOCKED
    assert calls == []
    approval_events = [event for event in events if event.kind == "approval"]
    assert len(approval_events) == 1
    request = ApprovalRequest.model_validate(approval_events[0].data)
    assert canary in request.target or canary in json.dumps(request.args, ensure_ascii=False)
    assert_no_private_canaries(records, events, (canary, path), allowed_approval=True)


def test_redact_arguments_redacts_paths_urls_directories_and_titles() -> None:
    redacted = redact_arguments(
        {
            "path": "docs/CANARY8A-PATH.txt",
            "url": "https://example.com/CANARY8A?token=CANARY8A",
            "directory": "docs/CANARY8A-DIR",
            "new_name": "CANARY8A-NAME.txt",
            "destination": "docs/CANARY8A-DEST",
            "title": "CANARY8A-TITLE",
            "query": "CANARY8A-QUERY",
            "content": "CANARY8A-PAYLOAD",
            "value": 40,
        }
    )
    dumped = json.dumps(redacted)
    for canary in (
        "CANARY8A-PATH",
        "CANARY8A?",
        "CANARY8A-DIR",
        "CANARY8A-NAME",
        "CANARY8A-DEST",
        "CANARY8A-TITLE",
        "CANARY8A-QUERY",
        "CANARY8A-PAYLOAD",
    ):
        assert canary not in dumped, canary
    assert redacted["value"] == 40


@pytest.mark.parametrize(
    "field",
    ["path", "url", "directory", "new_name", "destination", "title", "query", "content"],
)
def test_redact_arguments_redacts_each_private_argument_field(field: str) -> None:
    redacted = redact_arguments({field: "CANARY8A-FIELD-VALUE"})
    assert redacted[field].startswith("<redacted:"), (field, redacted)
