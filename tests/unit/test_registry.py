"""M3: authoritative tool registry, strict argument validation, adaptive catalog."""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from sunday.core.errors import DuplicateToolError, ToolArgumentError, UnknownToolError
from sunday.core.registry import ToolRegistry, build_default_registry
from sunday.core.schemas import ToolCategory

REQUIRED_TOOLS = {
    "app.open",
    "app.focus",
    "app.close",
    "system.status",
    "system.battery",
    "system.memory",
    "system.volume",
    "system.brightness",
    "system.lock",
    "system.shutdown",
    "system.restart",
    "browser.open",
    "browser.search",
    "browser.read",
    "browser.summarize",
    "file.list",
    "file.search",
    "file.read",
    "file.create",
    "file.rename",
    "file.move",
    "file.trash",
    "note.create",
    "note.read",
    "note.list",
}


@pytest.fixture
def registry() -> ToolRegistry:
    return build_default_registry()


def test_all_25_required_tools_registered(registry: ToolRegistry) -> None:
    assert len(registry) == 25
    assert set(registry.tool_ids()) == REQUIRED_TOOLS


def test_every_spec_is_simulated_and_typed(registry: ToolRegistry) -> None:
    for tool_id in registry.tool_ids():
        spec = registry.get(tool_id)
        assert spec.simulation is True
        assert issubclass(spec.args_model, BaseModel)
        assert spec.timeout_seconds > 0
        assert spec.category in set(ToolCategory)
        assert spec.input_schema()["type"] == "object"


def test_duplicate_registration_rejected(registry: ToolRegistry) -> None:
    with pytest.raises(DuplicateToolError):
        registry.register(registry.get("app.open"))


def test_unknown_tool_rejected(registry: ToolRegistry) -> None:
    with pytest.raises(UnknownToolError):
        registry.get("shell.run")


@pytest.mark.parametrize(
    ("tool", "args", "fragment"),
    [
        ("app.open", {}, "app_id"),
        ("app.open", {"app_id": "calculator", "extra": 1}, "extra"),
        ("app.open", {"app_id": "paint"}, "app_id"),
        ("system.volume", {"value": 150}, "value"),
        ("system.volume", {"value": "40"}, "value"),
        ("system.volume", {"value": 40.5}, "value"),
        ("file.read", {"path": "../secret.txt"}, "path"),
        ("file.read", {"path": "C:/Windows/win.ini"}, "path"),
        ("browser.open", {"url": "javascript:alert(1)"}, "url"),
        ("browser.open", {"url": "http://127.0.0.1:11434"}, "url"),
        ("note.read", {"title": ""}, "title"),
    ],
)
def test_invalid_arguments_rejected(
    registry: ToolRegistry, tool: str, args: dict, fragment: str
) -> None:
    with pytest.raises(ToolArgumentError, match=fragment):
        registry.validate_args(tool, args)


def test_valid_arguments_return_typed_model(registry: ToolRegistry) -> None:
    validated = registry.validate_args("system.volume", {"value": 40})
    assert validated.value == 40  # type: ignore[attr-defined]


def test_catalog_only_contains_selected_categories(registry: ToolRegistry) -> None:
    notes = registry.catalog([ToolCategory.NOTES])
    assert {spec.tool_id for spec in notes} == {"note.create", "note.read", "note.list"}
    multi = registry.catalog([ToolCategory.APPLICATIONS, ToolCategory.BROWSER])
    assert {spec.category for spec in multi} == {
        ToolCategory.APPLICATIONS,
        ToolCategory.BROWSER,
    }
    assert len(multi) < len(registry)


def test_catalog_is_stable_and_empty_for_no_categories(registry: ToolRegistry) -> None:
    assert registry.catalog([]) == []
    first = [spec.tool_id for spec in registry.catalog([ToolCategory.SYSTEM])]
    second = [spec.tool_id for spec in registry.catalog([ToolCategory.SYSTEM])]
    assert first == second
