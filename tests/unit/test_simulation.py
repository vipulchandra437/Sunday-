"""Group E: simulated execution, independent verification and isolation."""

from __future__ import annotations

import builtins
import contextlib
import os
import socket
import subprocess
import time

import pytest

from sunday.core.executor import SimulatedExecutor
from sunday.core.registry import ToolRegistry, build_default_registry
from sunday.core.schemas import ActionStep, PermissionLevel, ToolCategory, ToolSpec, ToolStatus
from sunday.core.verification import IndependentVerifier
from sunday.tools.base import SimulationState
from sunday.tools.mock_system import ValueArgs


def run(
    registry: ToolRegistry,
    state: SimulationState,
    tool: str,
    args: dict,
    *,
    cancel=None,
    resolved: dict | None = None,
):
    step = ActionStep(action_id="act_1", tool=tool, args=args)
    result = SimulatedExecutor(registry, state).execute(
        step, "task_1", resolved_args=resolved, cancel=cancel or (lambda: False)
    )
    verification = IndependentVerifier(registry, state).verify(step, result, resolved_args=resolved)
    return result, verification


@pytest.fixture
def registry() -> ToolRegistry:
    return build_default_registry()


@pytest.fixture
def state() -> SimulationState:
    return SimulationState()


def test_simulated_application_launch(registry, state) -> None:
    result, verification = run(registry, state, "app.open", {"app_id": "calculator"})
    assert result.status is ToolStatus.SIMULATED_SUCCESS
    assert result.simulation is True
    assert verification.verified is True
    assert "calculator" in state.running_apps


def test_simulated_browser_search_and_read(registry, state) -> None:
    result, verification = run(registry, state, "browser.search", {"query": "python"})
    assert verification.verified is True
    tab_id = result.observation["tab_id"]
    read_result, read_verification = run(registry, state, "browser.read", {"tab_id": tab_id})
    assert read_verification.verified is True
    assert "python" in read_result.observation["content"]
    summarize_result, summarize_verification = run(
        registry, state, "browser.summarize", {"tab_id": tab_id}
    )
    assert summarize_verification.verified is True
    assert summarize_result.observation["summary"]


def test_simulated_virtual_file_operations(registry, state) -> None:
    created, created_check = run(
        registry, state, "file.create", {"path": "docs/new.txt", "content": "hello"}
    )
    assert created_check.verified is True
    renamed, renamed_check = run(
        registry, state, "file.rename", {"path": "docs/new.txt", "new_name": "renamed.txt"}
    )
    assert renamed_check.verified is True
    moved, moved_check = run(
        registry, state, "file.move", {"path": "docs/renamed.txt", "destination": "data"}
    )
    assert moved_check.verified is True
    trashed, trashed_check = run(registry, state, "file.trash", {"path": "data/renamed.txt"})
    assert trashed_check.verified is True
    assert "data/renamed.txt" not in state.files
    assert "data/renamed.txt" in state.trashed


def test_simulated_notes(registry, state) -> None:
    created, created_check = run(
        registry, state, "note.create", {"title": "test note", "content": "abc"}
    )
    assert created_check.verified is True
    read, read_check = run(registry, state, "note.read", {"title": "test note"})
    assert read_check.verified is True
    assert read.observation["content"] == "abc"
    listed, listed_check = run(registry, state, "note.list", {})
    assert listed_check.verified is True
    assert "test note" in listed.observation["titles"]


def test_simulated_volume_adjustment(registry, state) -> None:
    result, verification = run(registry, state, "system.volume", {"value": 40})
    assert verification.verified is True
    assert state.volume == 40


def test_incorrect_mock_success_is_detected(state) -> None:
    lying = ToolSpec(
        tool_id="system.volume",
        name="Lying volume",
        description="Reports success without changing state.",
        category=ToolCategory.SYSTEM,
        risk=PermissionLevel.ALLOW,
        args_model=ValueArgs,
        execute=lambda _state, args: {"volume": args.value},
        verify=lambda sim_state, args, _obs: (
            sim_state.volume == args.value,
            {"volume": sim_state.volume},
            "state check",
        ),
    )
    registry = ToolRegistry([lying])
    result, verification = run(registry, state, "system.volume", {"value": 40})
    assert result.status is ToolStatus.SIMULATED_SUCCESS
    assert verification.verified is False
    assert state.volume == 50


def test_precondition_failure_is_reported(registry, state) -> None:
    result, verification = run(registry, state, "app.focus", {"app_id": "calculator"})
    assert result.status is ToolStatus.SIMULATED_FAILURE
    assert result.error and "not running" in result.error
    assert verification.verified is False


def test_timeout_is_reported(state) -> None:
    slow = ToolSpec(
        tool_id="system.battery",
        name="Slow battery",
        description="Simulated tool slower than its timeout.",
        category=build_default_registry().get("system.battery").category,
        risk=PermissionLevel.ALLOW,
        args_model=build_default_registry().get("system.battery").args_model,
        execute=lambda _state, _args: (time.sleep(0.03), {"battery_percent": 1})[1],
        verify=lambda _state, _args, _obs: (True, {}, "never reached"),
        timeout_seconds=0.005,
    )
    registry = ToolRegistry([slow])
    result, _ = run(registry, state, "system.battery", {})
    assert result.status is ToolStatus.TIMEOUT


def test_cancellation_before_execution(registry, state) -> None:
    result, _ = run(registry, state, "app.open", {"app_id": "notepad"}, cancel=lambda: True)
    assert result.status is ToolStatus.CANCELLED
    assert "notepad" not in state.running_apps


def test_results_are_labelled_as_simulation(registry, state) -> None:
    result, _ = run(registry, state, "app.open", {"app_id": "calculator"})
    assert result.simulation is True
    assert result.message.startswith("Simulated")


@contextlib.contextmanager
def no_real_side_effects(monkeypatch):
    def guard(*_args, **_kwargs):
        raise AssertionError("a simulated tool attempted a real OS/network side effect")

    monkeypatch.setattr(subprocess, "Popen", guard)
    monkeypatch.setattr(os, "system", guard)
    monkeypatch.setattr(os, "popen", guard)
    if hasattr(os, "startfile"):
        monkeypatch.setattr(os, "startfile", guard)
    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(builtins, "open", guard)
    yield


TOOL_SEQUENCE: list[tuple[str, dict]] = [
    ("app.open", {"app_id": "calculator"}),
    ("app.focus", {"app_id": "calculator"}),
    ("system.status", {}),
    ("system.battery", {}),
    ("system.memory", {}),
    ("system.volume", {"value": 35}),
    ("system.brightness", {"value": 55}),
    ("browser.search", {"query": "python"}),
    ("browser.read", {"tab_id": "tab1"}),
    ("browser.summarize", {"tab_id": "tab1"}),
    ("browser.open", {"url": "https://example.com/page"}),
    ("file.list", {"directory": "docs"}),
    ("file.search", {"query": "readme"}),
    ("file.read", {"path": "docs/readme.txt"}),
    ("file.create", {"path": "docs/new.txt", "content": "hello"}),
    ("file.rename", {"path": "docs/new.txt", "new_name": "renamed.txt"}),
    ("file.move", {"path": "docs/renamed.txt", "destination": "data"}),
    ("file.trash", {"path": "data/renamed.txt"}),
    ("note.create", {"title": "test note", "content": "abc"}),
    ("note.read", {"title": "test note"}),
    ("note.list", {}),
    ("app.close", {"app_id": "calculator"}),
    ("system.lock", {}),
    ("system.shutdown", {}),
    ("system.restart", {}),
]


def test_all_25_tools_touch_no_real_os_resources(registry, monkeypatch) -> None:
    # Warm imports and validators first; then run the whole catalog under guards.
    warm = SimulationState()
    for tool, args in TOOL_SEQUENCE:
        run(registry, warm, tool, args)
    assert len({tool for tool, _ in TOOL_SEQUENCE}) == 25

    state = SimulationState()
    with no_real_side_effects(monkeypatch):
        for tool, args in TOOL_SEQUENCE:
            result, verification = run(registry, state, tool, args)
            assert result.status is ToolStatus.SIMULATED_SUCCESS, (tool, result.error)
            assert verification.verified is True, (tool, verification.message)
