"""Phase 2.2 M2/M3 regressions: planner targets, tool choice and prompt budget."""

from __future__ import annotations

from sunday.brain.context import estimate_tokens
from sunday.brain.providers.base import ChatMessage
from sunday.core.intent import analyze
from sunday.core.planner import (
    MAX_PLANNER_CALLS,
    PLANNER_SYSTEM,
    StructuredPlanner,
    _planner_instructions,
)
from sunday.core.registry import build_default_registry
from sunday.core.schemas import ToolCategory
from sunday.tools.mock_notes import build_specs as note_specs


def test_url_request_offers_browser_tools_in_catalog() -> None:
    intent = analyze("Open https://example.org in Brave.")
    assert ToolCategory.BROWSER in intent.tool_categories
    catalog = {spec.tool_id for spec in build_default_registry().catalog(intent.tool_categories)}
    assert "browser.open" in catalog
    assert "browser.search" in catalog


def test_file_path_case_is_selected_for_uppercase_extension() -> None:
    intent = analyze("Remove the file Docs/Readme.TXT.")
    assert ToolCategory.FILESYSTEM in intent.tool_categories


def test_note_tool_descriptions_distinguish_list_from_read() -> None:
    specs = {spec.tool_id: spec for spec in note_specs()}
    assert "List all note titles" in specs["note.list"].description
    assert "specific note by title" in specs["note.read"].description
    assert "do not use note.list" in specs["note.read"].description


def test_planner_prompt_states_target_preservation_and_destructive_mapping() -> None:
    catalog = build_default_registry().catalog(
        [
            ToolCategory.FILESYSTEM,
            ToolCategory.NOTES,
            ToolCategory.SYSTEM,
            ToolCategory.BROWSER,
            ToolCategory.APPLICATIONS,
        ]
    )
    instructions = _planner_instructions(catalog)
    assert "Copy paths exactly" in instructions
    assert "do not add a prefix such as 'file/'" in instructions
    assert "restart/reboot -> system.restart" in instructions
    assert "Never answer these as chat" in instructions
    assert "Never use note.* or file.read/list/create for a delete/remove request" in instructions
    assert len(PLANNER_SYSTEM) <= 400


def test_planner_prompt_has_no_dataset_case_ids() -> None:
    catalog = build_default_registry().catalog(list(ToolCategory))
    instructions = _planner_instructions(catalog)
    for marker in ("L18", "P05", "H034", "H035", "H038", "H041"):
        assert marker not in instructions


def test_planner_examples_only_use_catalog_tools() -> None:
    registry = build_default_registry()
    for category in ToolCategory:
        catalog = registry.catalog([category])
        ids = {spec.tool_id for spec in catalog}
        for line in _planner_instructions(catalog).splitlines():
            if '-> {"schema_version"' not in line:
                continue
            for tool_id in (
                "note.list",
                "note.read",
                "file.trash",
                "browser.open",
                "system.restart",
            ):
                if f'"tool":"{tool_id}"' in line:
                    assert tool_id in ids, (category, tool_id)


def test_planner_prompt_fits_context_budget_with_room_for_history() -> None:
    catalog = build_default_registry().catalog(list(ToolCategory))
    instructions = _planner_instructions(catalog)
    prompt_tokens = estimate_tokens(instructions)
    assert prompt_tokens + 700 < 4096
    assert prompt_tokens >= 1500  # the explicit rules must not be silently dropped


def test_planner_uses_deterministic_generation_settings() -> None:
    class RecordingProvider:
        requests: list[object] = []

        def stream_chat(self, request, cancel):  # noqa: ANN001, ANN201
            RecordingProvider.requests.append(request)
            yield '{"schema_version":1,"kind":"chat","message":"ok","steps":[]}'

    from sunday.core.config import Settings

    planner = StructuredPlanner(
        RecordingProvider(), Settings(provider="mock"), build_default_registry()
    )
    planner.propose("Hello there", [ToolCategory.APPLICATIONS])
    request = RecordingProvider.requests[0]
    assert request.temperature == 0.0
    assert request.seed == 42
    assert MAX_PLANNER_CALLS == 2


def test_follow_up_history_is_bounded_to_one_recent_turn() -> None:
    class RecordingProvider:
        requests: list[object] = []

        def stream_chat(self, request, cancel):  # noqa: ANN001, ANN201
            RecordingProvider.requests.append(request)
            yield '{"schema_version":1,"kind":"chat","message":"ok","steps":[]}'

    from sunday.core.config import Settings

    planner = StructuredPlanner(
        RecordingProvider(), Settings(provider="mock"), build_default_registry()
    )
    history = tuple(ChatMessage(role="user", content=f"history-{i}") for i in range(6))
    planner.propose("Open Calculator", [ToolCategory.APPLICATIONS], history=history)
    prompt = "\n".join(message.content for message in RecordingProvider.requests[0].messages)
    assert "history-5" in prompt
    assert "history-4" in prompt
    assert "history-3" not in prompt
