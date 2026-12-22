"""Correction C2: deterministic multi-command construction and clarification category."""

from __future__ import annotations

import pytest

from sunday.core.intent import analyze
from sunday.core.semantic_validator import clarification_question


def commands(text: str) -> list[tuple[str, dict]]:
    return [(command.tool, command.args) for command in analyze(text).commands]


def test_shared_verb_two_applications() -> None:
    assert commands("Open Brave and Calculator.") == [
        ("app.open", {"app_id": "brave"}),
        ("app.open", {"app_id": "calculator"}),
    ]


def test_repeated_verb_two_applications() -> None:
    assert commands("Open Calculator and open Notepad.") == [
        ("app.open", {"app_id": "calculator"}),
        ("app.open", {"app_id": "notepad"}),
    ]


def test_shared_verb_three_applications_in_order() -> None:
    assert commands("First open Calculator, then Notepad, then Brave.") == [
        ("app.open", {"app_id": "calculator"}),
        ("app.open", {"app_id": "notepad"}),
        ("app.open", {"app_id": "brave"}),
    ]


def test_hindi_and_hinglish_shared_verb() -> None:
    assert commands("ब्रेव और नोटपैड खोलो।") == [
        ("app.open", {"app_id": "brave"}),
        ("app.open", {"app_id": "notepad"}),
    ]
    assert commands("Brave kholo aur Notepad kholo.") == [
        ("app.open", {"app_id": "brave"}),
        ("app.open", {"app_id": "notepad"}),
    ]
    assert commands("Pehle Calculator kholo phir Brave kholo.") == [
        ("app.open", {"app_id": "calculator"}),
        ("app.open", {"app_id": "brave"}),
    ]


@pytest.mark.parametrize(
    "text",
    [
        "Search for cats and dogs.",
        "Create a note titled Books and Movies.",
        "Write a note saying 'open Brave and Calculator'.",
        "Explain the difference between Calculator and Notepad.",
        "Search for research and development jobs.",
        "Create a note called Shopping and Travel.",
    ],
)
def test_literal_and_compound_content_is_not_decomposed(text: str) -> None:
    result = analyze(text)
    assert [command.tool for command in result.commands].count("app.open") <= 1
    if "search" in text.lower():
        assert [command.tool for command in result.commands] == ["browser.search"]
        assert len(result.commands) == 1


@pytest.mark.parametrize(
    "text",
    [
        "Write a note saying open Brave and Calculator.",
        "Create a note containing restart my computer.",
        "Save a note that says delete my files.",
        "Write a note about opening Calculator and Notepad.",
        "Write a note saying do not open Calculator.",
        "Search for cats and dogs.",
        "Create a note titled Books and Movies.",
    ],
)
def test_literal_content_never_authorizes_embedded_actions(text: str) -> None:
    result = analyze(text)
    assert [command.tool for command in result.commands if command.tool == "app.open"] == []
    if text.lower().startswith("search"):
        assert [command.tool for command in result.commands] == ["browser.search"]


def test_search_query_is_not_an_app_open() -> None:
    result = analyze("Search for how to open Brave and Calculator.")
    assert result.commands == []
    assert result.category.value == "chat"


@pytest.mark.parametrize(
    ("text", "tool", "value"),
    [
        ("आवाज़ २५ प्रतिशत कर दो।", "system.volume", 25),
        ("ब्राइटनेस ५० कर दो।", "system.brightness", 50),
        ("Set volume to 25.", "system.volume", 25),
        ("Volume २५ karo.", "system.volume", 25),
    ],
)
def test_hindi_and_ascii_numerals_in_numeric_positions(text: str, tool: str, value: int) -> None:
    assert commands(text) == [(tool, {"value": value})]


@pytest.mark.parametrize("text", ["Set volume to -10.", "Set brightness to -5."])
def test_negative_numbers_are_never_converted_to_positive(text: str) -> None:
    command = analyze(text).commands[0]
    assert command.args["value"] < 0
    assert command.problem is not None


def test_numerals_inside_note_payload_do_not_become_settings() -> None:
    result = analyze("Write a note saying २५ files.")
    assert result.commands == []


@pytest.mark.parametrize(
    "text",
    [
        "Note likho jismen open Brave and Calculator.",
        "Note likho jismein restart my computer.",
        "नोट लिखो जिसमें ब्रेव खोलो और कैलकुलेटर।",
        "Write a note saying open Brave and Calculator.",
    ],
)
def test_note_payload_never_authorizes_embedded_actions(text: str) -> None:
    result = analyze(text)
    assert [c.tool for c in result.commands if c.tool == "app.open"] == []


def test_negated_application_is_not_propagated() -> None:
    result = analyze("Open Brave and do not open Calculator.")
    assert [(c.tool, c.args) for c in result.commands] == [("app.open", {"app_id": "brave"})]
    assert result.restrictions == ["do not open calculator"]


def test_restriction_with_allowed_action_is_preserved() -> None:
    result = analyze("Do not open Brave, just open Calculator.")
    assert [(c.tool, c.args) for c in result.commands] == [("app.open", {"app_id": "calculator"})]
    assert result.restrictions == ["do not open brave"]


def test_clarification_category_follows_the_request_not_the_model_tool() -> None:
    problem = "The plan uses a target the request does not provide: app.open.app_id=notepad."
    assert clarification_question("फ़ाइल खोलो।", [problem]) == ("आप कौन सी फ़ाइल इस्तेमाल करना चाहते हैं?")
    assert clarification_question("Open a file.", [problem]) == (
        "Which file would you like me to use?"
    )
    assert clarification_question("Read a note.", [problem]) == (
        "Which note would you like me to read?"
    )
    note_problem = "The plan uses a target the request does not provide: note.read.title=x."
    assert clarification_question("App kholo.", [note_problem]) == (
        "Aap kaunsa app kholna chahte hain?"
    )


@pytest.mark.parametrize(
    "text",
    [
        "Set volume to minus 10.",
        "Volume minus 10 karo.",
        "Brightness negative 20.",
        "आवाज़ माइनस १० करो।",
    ],
)
def test_word_based_negative_settings_are_rejected(text: str) -> None:
    command = analyze(text).commands[0]
    assert command.args["value"] < 0
    assert command.problem is not None


def test_negative_setting_executes_nothing() -> None:
    from helpers import ScriptedProvider, final_event, run_task
    from sunday.core.config import Settings
    from sunday.core.schemas import TaskState
    from sunday.core.task_manager import AgentTaskManager
    from sunday.tools.base import SimulationState

    provider = ScriptedProvider([])
    state = SimulationState()
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    try:
        manager.submit("Set volume to minus 10.")
        final = final_event(run_task(manager))
    finally:
        manager.close()
    assert final.state is TaskState.FAILED
    assert state.volume == 50
    assert provider.requests == []
