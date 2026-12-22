from __future__ import annotations

import gc
import time
import tkinter
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from customtkinter.windows.widgets.appearance_mode.appearance_mode_tracker import (
    AppearanceModeTracker,
)
from customtkinter.windows.widgets.scaling.scaling_tracker import ScalingTracker

from sunday.brain.providers.base import ChatProvider
from sunday.brain.providers.mock import MockProvider
from sunday.brain.providers.ollama import OllamaProvider
from sunday.brain.session import ChatSession
from sunday.core.config import Settings
from sunday.core.errors import ProviderUnavailable
from sunday.ui.app import SundayApp

TAGS = {
    "models": [
        {
            "name": "llama3.2:latest",
            "model": "llama3.2:latest",
            "digest": "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72",
        }
    ]
}


def pump_until(app: SundayApp, predicate: Callable[[], bool], timeout: float = 4.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.update()
        if predicate():
            return
        time.sleep(0.01)
    raise AssertionError("UI condition not met in time")


def reset_ctk_globals() -> None:
    """CustomTkinter keeps global root/callback references; reset them between Tk roots."""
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


def test_mock_mode_is_unmistakable_and_health_check_reports_ready(make_app: Any) -> None:
    app = make_app(MockProvider(), start_health_check=True)
    pump_until(app, lambda: "Ready" in app.status_label.cget("text"))
    assert "TEST ONLY" in app.provider_label.cget("text")
    assert app.stop_button.cget("state") == "disabled"


def test_send_streams_reply_and_updates_history(make_app: Any) -> None:
    provider = MockProvider(chunks=("Hello ", "from ", "mock."), delay_seconds=0.005)
    app = make_app(provider)
    app.composer.insert("1.0", "Hi SUNDAY")
    app._on_send()
    pump_until(app, lambda: not app.session.is_busy and "Hello from mock." in app.transcript_text())
    transcript = app.transcript_text()
    assert "You" in transcript and "SUNDAY" in transcript
    assert app.composer.get("1.0", "end-1c") == ""
    history = app.session.history_snapshot()
    assert len(history) == 2 and history[0].content == "Hi SUNDAY"
    assert "Hello from mock." in history[1].content
    assert app.send_button.cget("state") == "normal"


def test_duplicate_send_blocked_stop_marks_incomplete_and_next_works(make_app: Any) -> None:
    provider = MockProvider(chunks=("one ", "two ", "three"), delay_seconds=0.06)
    app = make_app(provider)
    app.composer.insert("1.0", "first")
    app._on_send()
    pump_until(app, lambda: app.session.is_busy)
    app.composer.insert("1.0", "second")
    app._on_send()  # ignored while busy
    assert app.transcript_text().count("You\n") == 1
    assert app.send_button.cget("state") == "disabled"
    app._on_stop()
    pump_until(
        app,
        lambda: not app.session.is_busy and "Incomplete reply" in app.transcript_text(),
    )
    assert "Cancelled" in app.status_label.cget("text")
    assert app.session.history_snapshot() == []
    assert app.composer.get("1.0", "end-1c") == "second"

    app.composer.delete("1.0", "end")
    app.composer.insert("1.0", "next")
    app._on_send()
    pump_until(app, lambda: not app.session.is_busy and len(app.session.history_snapshot()) == 2)
    assert app.session.history_snapshot()[0].content == "next"


def test_clear_chat_removes_context_and_discards_stale_output(make_app: Any) -> None:
    provider = MockProvider(chunks=("alpha ", "beta ", "gamma"), delay_seconds=0.05)
    app = make_app(provider)
    app.composer.insert("1.0", "first")
    app._on_send()
    pump_until(app, lambda: not app.session.is_busy and len(app.session.history_snapshot()) == 2)
    assert "alpha" in app.transcript_text()
    app._on_clear()
    assert app.session.history_snapshot() == []
    assert "alpha" not in app.transcript_text()

    app.composer.insert("1.0", "cancel me")
    app._on_send()
    pump_until(app, lambda: app.session.is_busy)
    app._on_clear()
    assert "cancel me" not in app.transcript_text()
    pump_until(app, lambda: not app.session.is_busy)
    assert app.session.history_snapshot() == []
    app.update()
    assert "alpha" not in app.transcript_text() and "cancel me" not in app.transcript_text()

    app.composer.insert("1.0", "fresh")
    app._on_send()
    pump_until(app, lambda: not app.session.is_busy and len(app.session.history_snapshot()) == 2)
    assert app.session.history_snapshot()[0].content == "fresh"


def test_error_shows_inline_message_preserves_draft_and_retry_recovers(make_app: Any) -> None:
    provider = MockProvider(fail_with=ProviderUnavailable())
    app = make_app(provider)
    app.composer.insert("1.0", "keep this draft")
    app._on_send()
    pump_until(app, lambda: not app.session.is_busy and "Error" in app.status_label.cget("text"))
    assert "not reachable" in app.error_label.cget("text")
    assert "Error:" in app.transcript_text()
    assert app.composer.get("1.0", "end-1c") == "keep this draft"
    assert app.session.history_snapshot() == []

    app.start_health_check()
    pump_until(app, lambda: "Ready" in app.status_label.cget("text"))
    assert app.retry_button.cget("state") == "normal"


def test_oversized_message_warns_and_keeps_draft(make_app: Any) -> None:
    settings = Settings(provider="mock", context_total_tokens=1024, output_reserve_tokens=500)
    app = make_app(MockProvider(), settings)
    long_text = "word " * 600
    app.composer.insert("1.0", long_text)
    app._on_send()
    pump_until(app, lambda: "too long" in app.error_label.cget("text"))
    assert app.composer.get("1.0", "end-1c") == long_text
    assert "You\n" not in app.transcript_text()
    assert app.session.history_snapshot() == []


def test_hindi_hinglish_multiline_render_and_enter_handlers(make_app: Any) -> None:
    app = make_app(MockProvider(chunks=("ठीक है।\n", "Binary search samjha.")))
    text = "भारत की राजधानी क्या है?\nBinary search ko simple example se samjhao."
    app.composer.insert("1.0", text)
    assert app._on_return(None) == "break"
    pump_until(app, lambda: not app.session.is_busy and "ठीक है" in app.transcript_text())
    transcript = app.transcript_text()
    assert "भारत की राजधानी क्या है?" in transcript
    assert "Binary search ko simple example se samjhao." in transcript
    assert "ठीक है।" in transcript

    app.composer.insert("1.0", "line one")
    assert app._on_shift_return(None) is None
    app.composer.insert("end", "\nline two")
    assert app.composer.get("1.0", "end-1c") == "line one\nline two"


def test_desktop_starts_with_ollama_unavailable_and_recovers_on_retry(make_app: Any) -> None:
    state = {"up": False}

    def handler(request: httpx.Request) -> httpx.Response:
        if not state["up"]:
            raise httpx.ConnectError("connection refused", request=request)
        if request.url.path == "/api/tags":
            return httpx.Response(200, json=TAGS)
        if request.url.path == "/api/ps":
            return httpx.Response(200, json={"models": []})
        raise AssertionError(f"unexpected {request.url}")

    settings = Settings(provider="ollama")
    provider = OllamaProvider(transport=httpx.MockTransport(handler))
    app = make_app(provider, settings, start_health_check=True)
    pump_until(app, lambda: "Server unavailable" in app.status_label.cget("text"))
    assert app.retry_button.cget("state") == "normal"
    assert app.send_button.cget("state") == "normal"
    state["up"] = True
    app.start_health_check()
    pump_until(
        app,
        lambda: "Available (model not loaded)" in app.status_label.cget("text"),
    )


def test_close_during_generation_is_quick(make_app: Any) -> None:
    app = make_app(MockProvider(delay_seconds=5.0))
    app.composer.insert("1.0", "slow")
    app._on_send()
    app.update()
    started = time.monotonic()
    app.close()
    assert time.monotonic() - started < 2.0
