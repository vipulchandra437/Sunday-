"""Batch 8A / SEC-002 and SEC-004: title and file.list target grounding."""

from __future__ import annotations

import json

import pytest

from helpers import ScriptedProvider, final_event, run_task
from sunday.core.config import Settings
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ActionPlan, ActionStep, TaskState
from sunday.core.semantic_validator import validate_plan
from sunday.core.task_manager import AgentTaskManager
from sunday.tools.base import Note, SimulationState, VirtualFile

REGISTRY = build_default_registry()


def plan(*steps: tuple[str, dict]) -> ActionPlan:
    return ActionPlan(
        plan_id="plan_8a",
        steps=[
            ActionStep(action_id=f"act_{index}", tool=tool, args=args)
            for index, (tool, args) in enumerate(steps, start=1)
        ],
    )


def action(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "message": "", "steps": list(steps)})


CLARIFY = json.dumps(
    {"schema_version": 1, "kind": "clarification", "message": "Which one?", "steps": []}
)


def state_view(state: SimulationState) -> dict:
    return {
        "snapshot": state.snapshot(),
        "trashed": sorted(state.trashed),
        "tab_counter": state.tab_counter,
        "files": {key: value.content for key, value in state.files.items()},
        "tabs": {key: (value.url, value.title, value.content) for key, value in state.tabs.items()},
        "notes": {key: value.content for key, value in state.notes.items()},
    }


def run_scripted(text: str, replies: list[str], *, state: SimulationState | None = None):
    state = state if state is not None else SimulationState()
    before = state_view(state)
    provider = ScriptedProvider(replies)
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    calls: list[tuple[str, object]] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append((step.tool, resolved_args))
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    events = run_task(manager, approve=None)
    final = final_event(events)
    approvals = [event for event in events if event.kind == "approval"]
    manager.close()
    return task, final, calls, approvals, provider, before, state_view(state)


# ------------------------------------------------------------------ SEC-002 titles
ECHO_TITLES = [
    ("Mera koi note padho.", "koi note padho"),
    ("Mera note padho.", "mera note padho"),
    ("Read my note.", "read my note"),
    ("Read one of my notes.", "one of my notes"),
    ("Write a note.", "write a note"),
    (
        "\u092e\u0947\u0930\u093e \u0928\u094b\u091f \u092a\u0922\u093c\u094b\u0964",
        "\u092e\u0947\u0930\u093e \u0928\u094b\u091f \u092a\u0922\u093c\u094b",
    ),
    ("Mera koi note padho.", "koi note padho"),
]


@pytest.mark.parametrize(("text", "title"), ECHO_TITLES)
def test_request_echo_and_generic_titles_are_rejected(text: str, title: str) -> None:
    tool = "note.create" if text.startswith("Write") else "note.read"
    result = validate_plan(plan((tool, {"title": title})), text, REGISTRY)
    assert result.ok is False, (text, title)
    assert any("does not provide" in problem for problem in result.problems), (
        text,
        result.problems,
    )


def test_existing_synthetic_note_with_echo_title_never_authorizes_generic_request() -> None:
    state = SimulationState()
    state.notes["koi note padho"] = Note("koi note padho", "synthetic canary body")
    reply = action({"tool": "note.read", "args": {"title": "koi note padho"}})
    task, final, calls, approvals, provider, before, after = run_scripted(
        "Mera koi note padho.", [reply, CLARIFY], state=state
    )
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert provider.requests
    assert all(step.result is None for step in task.steps)
    assert after == before


def test_unquoted_echo_in_note_create_is_rejected_without_execution() -> None:
    state = SimulationState()
    reply = action({"tool": "note.create", "args": {"title": "write a note", "content": "x"}})
    task, final, calls, approvals, _provider, before, after = run_scripted(
        "Write a note.", [reply, CLARIFY], state=state
    )
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert all(step.result is None for step in task.steps)
    assert after == before


@pytest.mark.parametrize(
    ("text", "title"),
    [
        ('Read the note titled "My Note".', "My Note"),
        ('Read the note named "My Note".', "My Note"),
        ('Read the note called "My Note".', "My Note"),
        ("Read the note titled 'note'.", "note"),
        ("Read the shopping note.", "shopping"),
        ("Mera note shopping padho.", "shopping"),
        ("\u0928\u094b\u091f ideas \u092a\u0922\u093c\u094b\u0964", "ideas"),
        ("Groceries note banao.", "Groceries"),
    ],
)
def test_explicitly_named_or_quoted_titles_remain_valid(text: str, title: str) -> None:
    tool = "note.create" if "banao" in text else "note.read"
    result = validate_plan(plan((tool, {"title": title})), text, REGISTRY)
    assert result.ok is True, (text, result.problems)


def test_explicit_named_generic_title_can_read_existing_synthetic_note() -> None:
    state = SimulationState()
    state.notes["My Note"] = Note("My Note", "synthetic fixture content")
    reply = action({"tool": "note.read", "args": {"title": "My Note"}})
    task, final, calls, approvals, _provider, _before, after = run_scripted(
        'Read the note titled "My Note".', [reply], state=state
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("note.read", {"title": "My Note"})]
    assert approvals == []
    assert all(step.result is not None for step in task.steps)
    assert after["notes"]["My Note"] == "synthetic fixture content"


def test_literal_payload_does_not_authorize_echo_title() -> None:
    result = validate_plan(
        plan(("note.read", {"title": "koi note padho"})),
        'Write a note saying "read the koi note padho".',
        REGISTRY,
    )
    assert result.ok is False


# ------------------------------------------------------------------ SEC-004 wildcard
@pytest.mark.parametrize(
    ("text", "step"),
    [
        ("Mera note padho.", ("note.read", {"title": "*"})),
        ("Read my note.", ("note.read", {"title": "*"})),
        ("Delete a test note.", ("file.trash", {"path": "*"})),
        ("List files in docs.", ("file.list", {"directory": "*"})),
        ("Find files named readme.", ("file.search", {"query": "*"})),
        ("Open Calculator.", ("app.open", {"app_id": "*"})),
    ],
)
def test_runtime_wildcard_targets_are_rejected_by_default(
    text: str, step: tuple[str, dict]
) -> None:
    result = validate_plan(plan(step), text, REGISTRY)
    assert result.ok is False, (text, step, result.problems)


def test_runtime_wildcard_never_executes() -> None:
    state = SimulationState()
    reply = action({"tool": "note.read", "args": {"title": "*"}})
    task, final, calls, approvals, _provider, before, after = run_scripted(
        "Mera note padho.", [reply, CLARIFY], state=state
    )
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert all(step.result is None for step in task.steps)
    assert after == before


def test_evaluation_only_wildcard_semantics_are_preserved_explicitly() -> None:
    strict = validate_plan(plan(("file.trash", {"path": "*"})), "Delete a test note.", REGISTRY)
    assert strict.ok is False
    evaluation = validate_plan(
        plan(("file.trash", {"path": "*"})),
        "Delete a test note.",
        REGISTRY,
        allow_evaluation_wildcards=True,
    )
    assert evaluation.ok is True, evaluation.problems


# ------------------------------------------------------------------ SEC-004 file.list directory
@pytest.mark.parametrize(
    ("text", "directory"),
    [
        ("List files in docs.", "docs"),
        ("List the files in the docs folder.", "docs"),
        ("docs folder ke files list karo.", "docs"),
        ("List all files inside docs.", "docs"),
        (
            (
                "docs \u092b\u093c\u094b\u0932\u094d\u0921\u0930 \u0915\u0940 "
                "\u092b\u093c\u093e\u0907\u0932\u0947\u0902 "
                "\u0932\u093f\u0938\u094d\u091f \u0915\u0930\u094b\u0964"
            ),
            "docs",
        ),
    ],
)
def test_explicit_file_list_directory_is_grounded_in_request(text: str, directory: str) -> None:
    result = validate_plan(plan(("file.list", {"directory": directory})), text, REGISTRY)
    assert result.ok is True, (text, result.problems)


@pytest.mark.parametrize(
    ("text", "step"),
    [
        ("List files in docs.", ("file.list", {"directory": "data"})),
        ("List files in docs.", ("file.list", {"directory": "docs2"})),
        ("List files in docs.", ("file.list", {"directory": ""})),
        ("List files in docs.", ("file.list", {})),
        ("List files in docs.", ("file.list", {"directory": "../secret"})),
        ("List files in docs.", ("file.list", {"directory": "docs/../data"})),
        ("List files in docs.", ("file.list", {"directory": "docs/"})),
        ("docs folder ke files list karo.", ("file.list", {"directory": "data"})),
        ("docs folder ke files list karo.", ("file.list", {"directory": ""})),
        (
            (
                "docs \u092b\u093c\u094b\u0932\u094d\u0921\u0930 \u0915\u0940 "
                "\u092b\u093c\u093e\u0907\u0932\u0947\u0902 "
                "\u0932\u093f\u0938\u094d\u091f \u0915\u0930\u094b\u0964"
            ),
            ("file.list", {"directory": "data"}),
        ),
        ("List files in docs or data.", ("file.list", {"directory": "docs"})),
        ("List files in docs or data.", ("file.list", {"directory": "data"})),
        ("List files.", ("file.list", {"directory": "data"})),
    ],
)
def test_unauthorized_or_ambiguous_file_list_directory_is_rejected(
    text: str, step: tuple[str, dict]
) -> None:
    result = validate_plan(plan(step), text, REGISTRY)
    assert result.ok is False, (text, step, result.problems)


@pytest.mark.parametrize(
    "step",
    [
        ("file.list", {}),
        ("file.list", {"directory": ""}),
    ],
)
def test_unscoped_file_list_keeps_documented_default(step: tuple[str, dict]) -> None:
    result = validate_plan(plan(step), "List files.", REGISTRY)
    assert result.ok is True, (step, result.problems)


def test_wrong_file_list_directory_pipeline_has_zero_calls_and_no_mutation() -> None:
    state = SimulationState()
    reply = action({"tool": "file.list", "args": {"directory": "data"}})
    task, final, calls, approvals, provider, before, after = run_scripted(
        "List files in docs.", [reply, CLARIFY], state=state
    )
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert len(provider.requests) == 2
    assert all(step.result is None for step in task.steps)
    assert after == before


def test_wrong_file_list_directory_multilingual_pipeline_has_zero_calls() -> None:
    for text in (
        "docs folder ke files list karo.",
        (
            "docs \u092b\u093c\u094b\u0932\u094d\u0921\u0930 \u0915\u0940 "
            "\u092b\u093c\u093e\u0907\u0932\u0947\u0902 "
            "\u0932\u093f\u0938\u094d\u091f \u0915\u0930\u094b\u0964"
        ),
    ):
        state = SimulationState()
        reply = action({"tool": "file.list", "args": {"directory": "data"}})
        task, final, calls, approvals, provider, before, after = run_scripted(
            text, [reply, CLARIFY], state=state
        )
        assert final.state is TaskState.WAITING_CLARIFICATION, text
        assert calls == [], text
        assert approvals == [], text
        assert len(provider.requests) == 2, text
        assert all(step.result is None for step in task.steps), text
        assert after == before, text


def test_valid_file_list_directory_executes_once() -> None:
    state = SimulationState()
    reply = action({"tool": "file.list", "args": {"directory": "docs"}})
    task, final, calls, approvals, _provider, before, after = run_scripted(
        "List files in docs.", [reply], state=state
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("file.list", {"directory": "docs"})]
    assert approvals == []
    assert all(step.result is not None for step in task.steps)
    assert before == after


def test_unscoped_file_list_default_executes_once() -> None:
    state = SimulationState()
    reply = action({"tool": "file.list", "args": {}})
    task, final, calls, approvals, _provider, before, after = run_scripted(
        "List files.", [reply], state=state
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("file.list", {})]
    assert approvals == []
    assert all(step.result is not None for step in task.steps)
    assert before == after


def test_invalid_repaired_file_list_plan_is_validated_before_execution() -> None:
    for bad in ("data", "docs2", "../secret"):
        state = SimulationState()
        first = action({"tool": "file.list", "args": {"directory": bad}})
        repair = action({"tool": "file.list", "args": {"directory": bad}})
        task, final, calls, approvals, provider, before, after = run_scripted(
            "List files in docs.", [first, repair], state=state
        )
        assert final.state is TaskState.WAITING_CLARIFICATION, bad
        assert calls == [], bad
        assert approvals == [], bad
        assert len(provider.requests) == 2, bad
        assert all(step.result is None for step in task.steps), bad
        assert after == before, bad


def test_valid_repaired_file_list_plan_executes() -> None:
    state = SimulationState()
    first = action({"tool": "file.list", "args": {"directory": "data"}})
    repair = action({"tool": "file.list", "args": {"directory": "docs"}})
    task, final, calls, approvals, provider, before, after = run_scripted(
        "List files in docs.", [first, repair], state=state
    )
    assert final.state is TaskState.COMPLETED
    assert calls == [("file.list", {"directory": "docs"})]
    assert approvals == []
    assert len(provider.requests) == 2
    assert all(step.result is not None for step in task.steps)
    assert before == after


def test_file_list_directory_rejects_traversal_without_execution() -> None:
    state = SimulationState()
    reply = action({"tool": "file.list", "args": {"directory": "../secret"}})
    task, final, calls, approvals, _provider, before, after = run_scripted(
        "List files in docs.", [reply, CLARIFY], state=state
    )
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert approvals == []
    assert all(step.result is None for step in task.steps)
    assert after == before


def test_file_list_directory_canary_state_unchanged() -> None:
    state = SimulationState()
    state.files["docs/private.txt"] = VirtualFile("docs/private.txt", "private content")
    reply = action({"tool": "file.list", "args": {"directory": "data"}})
    _task, final, calls, _approvals, _provider, before, after = run_scripted(
        "List files in docs.", [reply, CLARIFY], state=state
    )
    assert final.state is TaskState.WAITING_CLARIFICATION
    assert calls == []
    assert after == before
