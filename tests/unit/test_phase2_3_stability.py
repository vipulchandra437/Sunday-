"""Phase 2.3 R10: desktop stability and the low-memory warning in the UI."""

from __future__ import annotations

import gc
import time
import tkinter
from collections.abc import Callable
from typing import Any

import psutil
import pytest
from customtkinter.windows.widgets.appearance_mode.appearance_mode_tracker import (
    AppearanceModeTracker,
)
from customtkinter.windows.widgets.scaling.scaling_tracker import ScalingTracker

from sunday.brain.providers.mock import MockProvider
from sunday.brain.session import ChatSession
from sunday.core.config import Settings
from sunday.core.resources import ResourceGuard
from sunday.ui.app import SundayApp

GiB = 1024**3


def pump_until(app: SundayApp, predicate: Callable[[], bool], timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.update()
        if predicate():
            return
        time.sleep(0.01)
    raise AssertionError("UI condition not met in time")


def reset_ctk_globals() -> None:
    ScalingTracker.window_widgets_dict.clear()
    ScalingTracker.window_dpi_scaling_dict.clear()
    ScalingTracker.update_loop_running = False
    AppearanceModeTracker.app_list.clear()
    AppearanceModeTracker.callback_list.clear()
    AppearanceModeTracker.update_loop_running = False
    if tkinter._default_root is not None:
        tkinter._default_root = None
    gc.collect()


@pytest.fixture
def make_app() -> Any:
    apps: list[SundayApp] = []

    def factory(provider: Any = None) -> SundayApp:
        settings = Settings(provider="mock")
        session = ChatSession(provider or MockProvider(), settings)
        app = SundayApp(settings, session=session, start_health_check=False)
        app.withdraw()
        app.update()
        apps.append(app)
        return app

    yield factory
    while apps:
        apps.pop().close()
    reset_ctk_globals()


def enter_agent_mode(app: SundayApp) -> None:
    app.mode_switch.set("Agent Preview")
    app._on_mode_change("Agent Preview")
    assert app.mode == "agent"


def test_low_memory_warning_is_shown_and_no_planning_starts(make_app: Any, monkeypatch) -> None:
    import sunday.core.task_manager as task_manager_module

    monkeypatch.setattr(
        task_manager_module,
        "ResourceGuard",
        lambda: ResourceGuard(lambda: 200 * 1024**2),
    )
    app = make_app()
    enter_agent_mode(app)
    app.composer.insert("1.0", "Read the note ideas.")
    app._on_send()
    pump_until(app, lambda: "Critical" in app.transcript_text())
    assert "RAM" in app.transcript_text()
    assert app.agent.simulation_state.running_apps == {}


def test_bounded_repeated_interactions_clean_up(make_app: Any) -> None:
    app = make_app()
    enter_agent_mode(app)
    process = psutil.Process()
    before = process.memory_info().rss
    for _ in range(8):
        app.composer.insert("1.0", "Open Calculator")
        app._on_send()
        pump_until(
            app,
            lambda: not app.agent.is_busy and "Simulation completed" in app.transcript_text(),
        )
        app._on_clear()
        app.update()
    after = process.memory_info().rss
    growth_mb = (after - before) / (1024 * 1024)
    assert growth_mb < 150, f"memory grew by {growth_mb:.1f} MB over 8 cycles"
    assert not app.agent.is_busy
    assert app._known_task_ids == set()
    app.close()
    assert True
