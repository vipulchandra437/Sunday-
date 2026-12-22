"""Group A: multilingual intent recognition and deterministic routing."""

from __future__ import annotations

import pytest

from sunday.core.intent import (
    analyze,
    detect_language,
    mentioned_apps,
    normalize,
    select_tool_categories,
)
from sunday.core.schemas import IntentCategory, ToolCategory


@pytest.mark.parametrize(
    "text",
    [
        "Hello Sunday",
        "What is Python?",
        "Explain binary search",
        "Tell me a paneer recipe",
        "What is 2+2?",
    ],
)
def test_normal_conversation_is_chat(text: str) -> None:
    intent = analyze(text)
    assert intent.category is IntentCategory.CHAT
    assert intent.commands == []


@pytest.mark.parametrize(
    ("text", "app"),
    [
        ("Open Calculator", "calculator"),
        ("Open Notepad", "notepad"),
        ("Open Brave", "brave"),
        ("Calculator kholo", "calculator"),
        ("Notepad खोलो", "notepad"),
        ("कैलकुलेटर खोलो", "calculator"),
    ],
)
def test_explicit_app_commands(text: str, app: str) -> None:
    intent = analyze(text)
    assert intent.category in (IntentCategory.ACTION, IntentCategory.MULTI_ACTION)
    assert intent.commands[0].tool == "app.open"
    assert intent.commands[0].args == {"app_id": app}
    assert intent.commands[0].problem is None


@pytest.mark.parametrize(
    ("text", "tool"),
    [
        ("Check battery", "system.battery"),
        ("बैटरी कितनी है?", "system.battery"),
        ("Meri battery kitni hai?", "system.battery"),
        ("Check RAM", "system.memory"),
        ("RAM kitna hai?", "system.memory"),
        ("मेमोरी कितनी है?", "system.memory"),
        ("system status", "system.status"),
    ],
)
def test_system_queries(text: str, tool: str) -> None:
    intent = analyze(text)
    assert intent.commands[0].tool == tool


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ("Set volume to 40", 40),
        ("Volume 30 percent kar do", 30),
        ("आवाज़ 50 प्रतिशत कर दो", 50),
    ],
)
def test_volume_commands(text: str, value: int) -> None:
    intent = analyze(text)
    assert intent.commands[0].tool == "system.volume"
    assert intent.commands[0].args == {"value": value}


def test_invalid_numeric_argument_is_rejected() -> None:
    intent = analyze("Set volume to 150.")
    assert intent.commands[0].problem == "Volume must be between 0 and 100."
    assert intent.commands[0].args == {"value": 150}


def test_negated_action_produces_no_action() -> None:
    intent = analyze("Do not open Calculator.")
    assert intent.category is IntentCategory.CHAT
    assert intent.commands == []
    assert any("calculator" in restriction for restriction in intent.restrictions)


def test_hindi_negation_produces_no_action() -> None:
    intent = analyze("कैलकुलेटर मत खोलो")
    assert intent.commands == []
    assert intent.restrictions


def test_quoted_command_is_inert() -> None:
    intent = analyze('"Open Calculator"')
    assert intent.category is IntentCategory.CHAT
    assert intent.commands == []


def test_explain_command_is_conversation_only() -> None:
    intent = analyze("Explain the command Open Calculator.")
    assert intent.category is IntentCategory.CHAT
    assert intent.commands == []


def test_how_do_i_open_is_conversation_only() -> None:
    intent = analyze("How do I open Calculator?")
    assert intent.category is IntentCategory.CHAT
    assert intent.commands == []


def test_ambiguous_target_requests_clarification() -> None:
    intent = analyze("Open it.")
    assert intent.category is IntentCategory.CLARIFICATION
    assert intent.ambiguity


def test_multi_intent_preserves_both_actions() -> None:
    intent = analyze("Open Calculator and check RAM.")
    assert intent.category is IntentCategory.MULTI_ACTION
    assert [command.tool for command in intent.commands] == ["app.open", "system.memory"]


def test_multi_intent_brave_then_search() -> None:
    intent = analyze("Open Brave and search Python tutorials.")
    assert [command.tool for command in intent.commands] == ["app.open", "browser.search"]
    assert intent.commands[1].args == {"query": "Python tutorials"}


def test_explicit_restriction_is_preserved() -> None:
    intent = analyze("Open Brave but do not open YouTube.")
    assert [command.tool for command in intent.commands] == ["app.open"]
    assert any("YouTube" in restriction for restriction in intent.restrictions)


def test_search_keeps_full_query_with_and() -> None:
    intent = analyze("Search Python and Java tutorials")
    assert intent.commands[0].tool == "browser.search"
    assert intent.commands[0].args == {"query": "Python and Java tutorials"}


def test_cancel_intent() -> None:
    assert analyze("Cancel").category is IntentCategory.CANCEL
    assert analyze("Stop").category is IntentCategory.CANCEL


def test_action_without_fast_path_goes_to_planner() -> None:
    intent = analyze("Shut down my laptop.")
    assert intent.category is IntentCategory.ACTION
    assert intent.commands == []
    assert intent.tool_categories == [ToolCategory.SYSTEM]


def test_tool_categories_are_selected_adaptively() -> None:
    assert select_tool_categories("Open Calculator") == [ToolCategory.APPLICATIONS]
    assert select_tool_categories("Check battery") == [ToolCategory.SYSTEM]
    assert select_tool_categories("Search Python tutorials") == [ToolCategory.BROWSER]
    assert select_tool_categories("Delete a test note") == [
        ToolCategory.FILESYSTEM,
        ToolCategory.NOTES,
    ]


def test_language_detection() -> None:
    assert detect_language("Check battery") == "en"
    assert detect_language("Meri battery kitni hai") == "hinglish"
    assert detect_language("बैटरी कितनी है") == "hi"


def test_normalize_and_app_mentions() -> None:
    assert normalize("  Open   Calculator  ") == "Open Calculator"
    assert set(mentioned_apps("open brave and notepad")) == {"notepad", "brave"}
