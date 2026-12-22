"""Group F: Agent Preview UI, trusted approval dialog, Stop, stale events."""

from __future__ import annotations

import gc
import json
import time
import tkinter
from collections.abc import Callable
from typing import Any

import pytest
from customtkinter.windows.widgets.appearance_mode.appearance_mode_tracker import (
    AppearanceModeTracker,
)
from customtkinter.windows.widgets.scaling.scaling_tracker import ScalingTracker

from helpers import BlockingProvider, ScriptedProvider
from sunday.brain.providers.base import ChatProvider
from sunday.brain.providers.mock import MockProvider
from sunday.brain.session import ChatSession
from sunday.core.config import Settings
from sunday.core.schemas import (
    AgentEvent,
    ApprovalOutcome,
    ApprovalRequest,
    TaskRecord,
    TaskState,
)
from sunday.ui.app import SundayApp
from sunday.ui.approval_dialog import ApprovalDialog
from sunday.ui.task_card import task_header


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

    def factory(
        provider: ChatProvider | None = None,
        settings: Settings | None = None,
        *,
        start_health_check: bool = False,
    ) -> SundayApp:
        settings = settings or Settings(provider="mock")
        provider = provider or MockProvider()
        session = ChatSession(provider, settings)
        app = SundayApp(settings, session=session, start_health_check=start_health_check)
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


def planner_action(*steps: dict) -> str:
    return json.dumps({"schema_version": 1, "kind": "action", "steps": list(steps)})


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


def test_mode_switch_shows_simulation_badge(make_app: Any) -> None:
    app = make_app()
    assert app.mode == "chat"
    assert app.sim_badge.grid_info() == {}
    enter_agent_mode(app)
    assert app.sim_badge.grid_info() != {}
    assert app.activity_panel.grid_info() != {}
    assert "Simulation only" in app.hint_label.cget("text")
    app.mode_switch.set("Chat")
    app._on_mode_change("Chat")
    assert app.mode == "chat"
    assert app.sim_badge.grid_info() == {}
    assert app.activity_panel.grid_info() == {}


def test_agent_fast_path_renders_task_card(make_app: Any) -> None:
    app = make_app(MockProvider())
    enter_agent_mode(app)
    send(app, "Open Calculator")
    pump_until(app, lambda: "Simulation completed" in app.transcript_text())
    text = app.transcript_text()
    assert "SUNDAY Task · task_" in text
    assert "Requested: Open Calculator" in text
    assert "SIMULATION ONLY" in text
    assert "Step 1/1 · app.open" in text
    assert "Result: Simulation completed" in text
    assert "calculator" in app.agent.simulation_state.running_apps
    # Activity panel received redacted records.
    panel_text = app.activity_panel.text.get("1.0", "end-1c")
    assert "app.open" in panel_text


def test_hindi_request_renders_and_completes(make_app: Any) -> None:
    app = make_app(MockProvider())
    enter_agent_mode(app)
    send(app, "बैटरी कितनी है?")
    pump_until(app, lambda: "Simulation completed" in app.transcript_text())
    assert "बैटरी कितनी है?" in app.transcript_text()


def test_approval_dialog_defaults_to_deny_and_enter_never_approves(make_app: Any) -> None:
    app = make_app()
    decisions: list[ApprovalOutcome] = []
    dialog = ApprovalDialog(
        app, approval_request(), lambda _aid, outcome: decisions.append(outcome)
    )
    dialog.withdraw()
    dialog.update()
    try:
        assert dialog.approve_button.cget("text") == "Approve Once"
        assert dialog.deny_button.cget("text") == "Deny"
        assert "SIMULATION ONLY" in dialog.simulation_label.cget("text")
        assert dialog.bind("<Return>")  # Enter is bound to the deny handler
        assert dialog._deny_and_break() == "break"
        assert decisions == [ApprovalOutcome.DENIED]
        dialog._approve()  # ignored: already decided
        assert decisions == [ApprovalOutcome.DENIED]
    finally:
        if dialog.winfo_exists():
            dialog.destroy()


def test_approval_dialog_approve_once(make_app: Any) -> None:
    app = make_app()
    decisions: list[ApprovalOutcome] = []
    dialog = ApprovalDialog(
        app, approval_request(), lambda _aid, outcome: decisions.append(outcome)
    )
    dialog.withdraw()
    dialog.update()
    dialog._approve()
    assert decisions == [ApprovalOutcome.APPROVED]


def test_agent_approval_flow_approve(make_app: Any) -> None:
    provider = ScriptedProvider(
        [planner_action({"tool": "file.trash", "args": {"path": "docs/readme.txt"}})]
    )
    app = make_app(provider)
    enter_agent_mode(app)
    send(app, "Delete the file docs/readme.txt")
    pump_until(app, lambda: app._approval_dialog is not None)
    dialog = app._approval_dialog
    assert dialog is not None
    assert dialog.request.tool == "file.trash"
    dialog._approve()
    pump_until(app, lambda: "Simulation completed" in app.transcript_text())
    assert "docs/readme.txt" in app.agent.simulation_state.trashed


def test_agent_approval_flow_deny_blocks(make_app: Any) -> None:
    provider = ScriptedProvider(
        [planner_action({"tool": "file.trash", "args": {"path": "docs/readme.txt"}})]
    )
    app = make_app(provider)
    enter_agent_mode(app)
    send(app, "Delete the file docs/readme.txt")
    pump_until(app, lambda: app._approval_dialog is not None)
    app._approval_dialog._deny()  # type: ignore[union-attr]
    pump_until(app, lambda: "You denied" in app.transcript_text())
    assert "docs/readme.txt" in app.agent.simulation_state.files
    assert app.agent.simulation_state.trashed == {}


def test_stop_during_approval_closes_dialog(make_app: Any) -> None:
    provider = ScriptedProvider(
        [planner_action({"tool": "file.trash", "args": {"path": "docs/readme.txt"}})]
    )
    app = make_app(provider)
    enter_agent_mode(app)
    send(app, "Delete the file docs/readme.txt")
    pump_until(app, lambda: app._approval_dialog is not None)
    app._on_stop()
    pump_until(app, lambda: app._approval_dialog is None and "Cancelled" in app.transcript_text())
    assert "docs/readme.txt" in app.agent.simulation_state.files


def test_stop_during_planning_is_non_blocking(make_app: Any) -> None:
    app = make_app(BlockingProvider())
    enter_agent_mode(app)
    started = time.monotonic()
    send(app, "Lock my computer")
    assert time.monotonic() - started < 0.5  # inference never runs on the Tk thread
    pump_until(app, lambda: app.agent.is_busy)
    app._on_stop()
    pump_until(app, lambda: "Cancelled" in app.transcript_text(), timeout=10)


def test_mode_switch_refused_while_busy(make_app: Any) -> None:
    app = make_app(BlockingProvider())
    enter_agent_mode(app)
    send(app, "Lock my computer")
    pump_until(app, lambda: app.agent.is_busy)
    app._on_mode_change("Chat")
    assert app.mode == "agent"
    assert "Wait for the current task" in app.error_label.cget("text")
    app._on_stop()
    pump_until(app, lambda: "Cancelled" in app.transcript_text(), timeout=10)


def test_stale_agent_event_is_ignored(make_app: Any) -> None:
    app = make_app()
    before = app.transcript_text()
    stale = AgentEvent(
        task_id="task_from_an_older_session",
        generation=1,
        kind="final",
        state=TaskState.COMPLETED,
        message="OLD RESULT MUST NOT APPEAR",
    )
    app._handle_agent_event(stale)
    assert app.transcript_text() == before


def test_clear_in_agent_mode_resets_task_tracking(make_app: Any) -> None:
    app = make_app()
    enter_agent_mode(app)
    app._known_task_ids.add("task_x")
    app._on_clear()
    assert app._known_task_ids == set()
    assert app.activity_panel.text.get("1.0", "end-1c") == ""


def test_clean_shutdown_with_agent_running(make_app: Any) -> None:
    app = make_app(BlockingProvider())
    enter_agent_mode(app)
    send(app, "Lock my computer")
    pump_until(app, lambda: app.agent.is_busy)
    started = time.monotonic()
    app.close()
    assert time.monotonic() - started < 5


def test_task_card_formatter() -> None:
    task = TaskRecord(
        task_id="task_demo",
        generation=1,
        request_text="Open Calculator",
        created_at=0.0,
        deadline_at=1.0,
    )
    text = task_header(task)
    assert "task_demo" in text
    assert "Open Calculator" in text
    assert "SIMULATION ONLY" in text
    assert "No real applications" in text


def test_agent_preview_clarification_follow_up_completes_simulation(make_app: Any) -> None:
    provider = ScriptedProvider([])
    app = make_app(provider)
    enter_agent_mode(app)
    assert "Agent Preview — simulated tools only" in app.transcript_text()
    send(app, "Open it.")
    pump_until(app, lambda: "Which app" in app.transcript_text())
    assert "Needs your input" in app.status_label.cget("text")
    send(app, "Calculator.")
    pump_until(app, lambda: "Simulation completed" in app.transcript_text())
    assert "calculator" in app.agent.simulation_state.running_apps
    assert provider.requests == []  # clarification follow-up stays deterministic
    assert "No real system changes were made" in app.transcript_text()
    assert "SIMULATION ONLY" in app.transcript_text()


def test_chat_and_agent_labels_are_truthful(make_app: Any) -> None:
    app = make_app()
    assert "Text chat only" in app.transcript_text()
    assert "Chat only" in app.hint_label.cget("text")
    enter_agent_mode(app)
    assert "SIMULATION ONLY" in app.sim_badge.cget("text")
    assert "Simulation only" in app.hint_label.cget("text")
    assert "No real applications" in app.transcript_text()
    app.mode_switch.set("Chat")
    app._on_mode_change("Chat")
    assert "Chat only" in app.hint_label.cget("text")
