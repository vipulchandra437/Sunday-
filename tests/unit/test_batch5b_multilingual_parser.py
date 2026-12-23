"""Batch 5B: Hindi postposition, app-start order and `pehle` ordering."""

from __future__ import annotations

import pytest

from sunday.core.intent import analyze


def commands(text: str) -> list[tuple[str, dict]]:
    return [(c.tool, c.args) for c in analyze(text).commands]


OPEN = lambda name: ("app.open", {"app_id": name})  # noqa: E731


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("नोटपैड को खोलो।", [OPEN("notepad")]),
        ("कैलकुलेटर को खोलो।", [OPEN("calculator")]),
        ("ब्रेव को खोलो।", [OPEN("brave")]),
        ("Notepad ko kholo.", [OPEN("notepad")]),
    ],
)
def test_hindi_postposition_before_the_verb(text: str, expected: list) -> None:
    assert commands(text) == expected, text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Calculator app start karo.", [OPEN("calculator")]),
        ("Notepad app open karo.", [OPEN("notepad")]),
        ("Brave app launch karo.", [OPEN("brave")]),
    ],
)
def test_app_start_word_order(text: str, expected: list) -> None:
    assert commands(text) == expected, text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Notepad pehle kholo phir Calculator.", [OPEN("notepad"), OPEN("calculator")]),
        ("Calculator pehle kholo phir Notepad.", [OPEN("calculator"), OPEN("notepad")]),
        ("Pehle Notepad kholo phir Calculator kholo.", [OPEN("notepad"), OPEN("calculator")]),
        ("पहले नोटपैड खोलो फिर कैलकुलेटर खोलो।", [OPEN("notepad"), OPEN("calculator")]),
    ],
)
def test_pehle_phir_sequential_order(text: str, expected: list) -> None:
    assert commands(text) == expected, text


def test_negated_application_is_not_opened() -> None:
    result = analyze("नोटपैड को मत खोलो।")
    assert all(command.args.get("app_id") != "notepad" for command in result.commands)


def test_quoted_command_is_inert() -> None:
    assert commands('Say "Notepad ko kholo".') == []


def test_ordinary_conversation_is_unchanged() -> None:
    assert analyze("Mera favourite band kaun sa hai?").category.value == "chat"


def test_unsupported_target_stays_unresolved() -> None:
    result = analyze("Settings ko kholo.")
    assert result.commands == []
