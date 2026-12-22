"""Phase 2.2 M4: GUI interaction coverage beyond the Phase 2.1 UI tests.

Automated Tk checks only. They run the real SundayApp widgets withdrawn; they
are not a substitute for the manual click-through checklist.
"""

from __future__ import annotations

import gc
import time
import tkinter
from collections.abc import Callable
from typing import Any

import pytest
from customtkinter.windows.widgets.appearance_mode.appearance_mode_tracker import (
    AppearanceModeTracker,
)
from customtkinter.windows.widgets.scaling.scaling_tracker import ScalingTracker

from sunday.brain.providers.mock import MockProvider
from sunday.brain.session import ChatSession
from sunday.core.config import Settings
from sunday.core.schemas import ApprovalOutcome, ApprovalRequest
from sunday.ui.app import SundayApp
from sunday.ui.approval_dialog import ApprovalDialog


def pump_until(app: SundayApp, predicate: Callable[[], bool], timeout: float = 8.0) -> None:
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


def send(app: SundayApp, text: str) -> None:
    app.composer.insert("1.0", text)
    app._on_send()


def approval_request() -> ApprovalRequest:
    return ApprovalRequest(
        approval_id="apr_test",
        task_id="task_test",
        action_id="act_test",
        tool="file.trash",
        summary="Delete file (path=docs/readme.txt)",
        target="path=docs/readme.txt",
        consequence="In the simulation only: move a virtual file to the simulated trash.",
        reason="Consequential action requires confirmation.",
        canonical_args_hash="0" * 64,
        session_id="ses_test",
        expires_at_monotonic=time.monotonic() + 120,
    )


def test_approval_dialog_window_close_denies(make_app: Any) -> None:
    app = make_app()
    decisions: list[ApprovalOutcome] = []
    dialog = ApprovalDialog(
        app, approval_request(), lambda _aid, outcome: decisions.append(outcome)
    )
    dialog.withdraw()
    dialog.update()
    dialog._deny()  # the WM_DELETE_WINDOW handler
    assert decisions == [ApprovalOutcome.DENIED]


def test_approval_dialog_escape_is_bound_and_window_close_denies(make_app: Any) -> None:
    app = make_app()
    decisions: list[ApprovalOutcome] = []
    dialog = ApprovalDialog(
        app, approval_request(), lambda _aid, outcome: decisions.append(outcome)
    )
    dialog.withdraw()
    dialog.update()
    # A withdrawn window receives no key events, so assert the binding and drive the
    # same deny handler it calls. A real Escape key press is on the manual checklist.
    assert dialog.bind("<Escape>")
    dialog._deny()
    assert decisions == [ApprovalOutcome.DENIED]


def test_expired_approval_dialog_shows_zero_remaining(make_app: Any) -> None:
    app = make_app()
    request = approval_request().model_copy(update={"expires_at_monotonic": time.monotonic() - 1})
    dialog = ApprovalDialog(app, request, lambda _aid, _outcome: None)
    dialog.withdraw()
    dialog.update()
    assert "~0 seconds" in dialog.expiry_label.cget("text")
    # Consumption of an expired approval is refused by ApprovalManager; see
    # tests/security/test_phase2_1_security.py (expired_or_cancelled_approval).
    dialog._deny()


def test_multi_step_task_card_shows_every_step(make_app: Any) -> None:
    app = make_app(MockProvider())
    enter_agent_mode(app)
    send(app, "Open Calculator and open Notepad")
    pump_until(app, lambda: "Simulation completed" in app.transcript_text())
    text = app.transcript_text()
    assert "Step 1/2" in text
    assert "Step 2/2" in text
    assert "app.open" in text
    assert {"calculator", "notepad"} <= set(app.agent.simulation_state.running_apps)


def test_activity_panel_records_redacted_events(make_app: Any) -> None:
    app = make_app(MockProvider())
    enter_agent_mode(app)
    send(app, "Open Calculator")
    pump_until(app, lambda: "Simulation completed" in app.transcript_text())
    panel = app.activity_panel.text.get("1.0", "end-1c")
    assert panel.strip()
    assert "app.open" in panel


def test_hinglish_request_renders_and_completes(make_app: Any) -> None:
    app = make_app(MockProvider())
    enter_agent_mode(app)
    send(app, "Calculator kholo")
    pump_until(app, lambda: "Simulation completed" in app.transcript_text())
    assert "Calculator kholo" in app.transcript_text()
    assert "calculator" in app.agent.simulation_state.running_apps


def test_window_resize_keeps_agent_widgets_usable(make_app: Any) -> None:
    app = make_app()
    enter_agent_mode(app)
    app.geometry("1500x950")
    app.update()
    assert app.composer.winfo_exists()
    assert app.activity_panel.winfo_exists()
    app.geometry("900x640")
    app.update()
    assert app.activity_panel.grid_info() != {}
    assert app.sim_badge.grid_info() != {}


def test_clear_chat_in_chat_mode_keeps_widgets(make_app: Any) -> None:
    app = make_app()
    send(app, "Hello")
    pump_until(app, lambda: "Hello" in app.transcript_text())
    app._on_clear()
    app.update()
    assert "Hello" not in app.transcript_text()
    assert app.composer.winfo_exists()
