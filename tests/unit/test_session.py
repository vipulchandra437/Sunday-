from __future__ import annotations

import queue
import time

import pytest

from sunday.brain.providers.base import ProviderState
from sunday.brain.providers.mock import MockProvider
from sunday.brain.session import ChatSession, SessionEvent
from sunday.core.config import Settings
from sunday.core.errors import (
    EmptyMessageError,
    ProviderUnavailable,
    SessionBusyError,
)


def make_settings(**overrides: object) -> Settings:
    data: dict[str, object] = {"provider": "mock", "max_history_turns": 20}
    data.update(overrides)
    return Settings(**data)


def wait_for_final(
    session: ChatSession, timeout: float = 3.0, request_id: str | None = None
) -> tuple[list[str], SessionEvent]:
    chunks: list[str] = []
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        remaining = max(0.01, deadline - time.monotonic())
        try:
            event = session.events.get(timeout=remaining)
        except queue.Empty:
            break
        if request_id is not None and event.request_id != request_id:
            continue
        if event.kind == "chunk":
            chunks.append(event.text)
        else:
            return chunks, event
    raise AssertionError("No final session event received in time")


def wait_until_idle(session: ChatSession, timeout: float = 3.0) -> None:
    deadline = time.monotonic() + timeout
    while session.is_busy and time.monotonic() < deadline:
        time.sleep(0.01)
    assert not session.is_busy


def test_mock_provider_is_explicitly_test_only() -> None:
    provider = MockProvider()
    status = provider.check_status()
    assert status.state is ProviderState.READY
    assert provider.is_mock is True
    assert "TEST ONLY" in provider.display_name
    assert "TEST ONLY" in status.detail


def test_send_adds_turn_pair_on_completion() -> None:
    session = ChatSession(MockProvider(), make_settings())
    try:
        request_id = session.send("Hello")
        chunks, final = wait_for_final(session)
        assert final.kind == "done" and not final.interrupted
        assert final.request_id == request_id
        assert "Mock reply" in "".join(chunks)
        history = session.history_snapshot()
        assert [m.role for m in history] == ["user", "assistant"]
        assert history[0].content == "Hello"
        assert "Mock reply" in history[1].content
    finally:
        session.close()


def test_empty_message_and_duplicate_send_rejected() -> None:
    session = ChatSession(MockProvider(delay_seconds=0.05), make_settings())
    try:
        with pytest.raises(EmptyMessageError):
            session.send("   \n")
        first_id = session.send("first")
        with pytest.raises(SessionBusyError):
            session.send("second")
        _, final = wait_for_final(session)
        assert final.request_id == first_id
        assert len(session.history_snapshot()) == 2
    finally:
        session.close()


def test_cancel_marks_interrupted_and_keeps_partial_out_of_context() -> None:
    session = ChatSession(MockProvider(delay_seconds=0.08), make_settings())
    try:
        session.send("stop me")
        first = session.events.get(timeout=2)
        assert first.kind == "chunk"
        assert session.cancel() is True
        _, final = wait_for_final(session)
        assert final.kind == "done"
        assert final.interrupted is True
        assert session.history_snapshot() == []
        assert session.is_busy is False
        # Next request still works after a cancelled one.
        request_id = session.send("next")
        _, final = wait_for_final(session)
        assert final.request_id == request_id and final.kind == "done"
        assert not final.interrupted
        assert len(session.history_snapshot()) == 2
    finally:
        session.close()


def test_provider_error_reports_typed_event_and_no_history() -> None:
    session = ChatSession(MockProvider(fail_with=ProviderUnavailable()), make_settings())
    try:
        session.send("hello")
        chunks, final = wait_for_final(session)
        assert chunks == []
        assert final.kind == "error"
        assert final.error_kind == "server_unavailable"
        assert final.interrupted is False
        assert "not reachable" in final.message
        assert session.history_snapshot() == []
        assert session.is_busy is False
    finally:
        session.close()


def test_mid_stream_error_marks_partial_not_in_context() -> None:
    provider = MockProvider(
        chunks=("partial ", "more ", "done"), fail_with=ProviderUnavailable(), fail_after_chunks=1
    )
    session = ChatSession(provider, make_settings())
    try:
        session.send("hello")
        chunks, final = wait_for_final(session)
        assert chunks == ["partial "]
        assert final.kind == "error"
        assert final.interrupted is True
        assert session.history_snapshot() == []
    finally:
        session.close()


def test_clear_removes_history_and_invalidates_old_request() -> None:
    session = ChatSession(MockProvider(delay_seconds=0.06), make_settings())
    try:
        old_id = session.send("old message")
        session.clear()
        wait_until_idle(session)
        assert session.history_snapshot() == []
        new_id = session.send("new message")
        assert new_id != old_id
        chunks, final = wait_for_final(session, request_id=new_id)
        assert final.request_id == new_id and final.kind == "done"
        history = session.history_snapshot()
        assert len(history) == 2
        assert history[0].content == "new message"
    finally:
        session.close()


def test_history_is_bounded_by_max_turns() -> None:
    session = ChatSession(MockProvider(), make_settings(max_history_turns=2))
    try:
        for i in range(5):
            session.send(f"message {i}")
            _, final = wait_for_final(session)
            assert final.kind == "done"
        history = session.history_snapshot()
        assert len(history) == 4
        assert [m.role for m in history] == ["user", "assistant", "user", "assistant"]
        assert history[0].content == "message 3"
        assert history[2].content == "message 4"
    finally:
        session.close()


def test_close_cancels_active_worker_quickly() -> None:
    provider = MockProvider(delay_seconds=5.0)
    session = ChatSession(provider, make_settings())
    session.send("long task")
    time.sleep(0.05)
    started = time.monotonic()
    session.close()
    elapsed = time.monotonic() - started
    assert elapsed < 2.0
    assert session.is_busy is False or not session.is_busy
