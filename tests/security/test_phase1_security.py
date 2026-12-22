from __future__ import annotations

import logging
import time

import httpx
import pytest

from sunday.brain.providers.base import CancelToken, ChatMessage, ChatRequest, ProviderState
from sunday.brain.providers.mock import MockProvider
from sunday.brain.providers.ollama import OllamaProvider
from sunday.brain.session import ChatSession, create_provider
from sunday.core.config import Settings, load_settings
from sunday.core.errors import ConfigError, ModelNotVerifiedError, ProviderUnsupportedResponse


def test_cloud_and_remote_flags_cannot_be_enabled() -> None:
    for env in (
        {"SUNDAY_ONLINE_AI_ENABLED": "true"},
        {"SUNDAY_INFERENCE_MODE": "HYBRID"},
        {"SUNDAY_REMOTE_ENABLED": "true"},
    ):
        with pytest.raises(ConfigError):
            load_settings(env)


def test_ollama_provider_rejects_remote_backed_models() -> None:
    for model in ("llama3.2:latest-cloud", "gemma4:31b-cloud", "other:latest"):
        with pytest.raises(ModelNotVerifiedError):
            OllamaProvider(model=model)


def test_provider_selection_never_falls_back() -> None:
    settings = load_settings({"SUNDAY_PROVIDER": "ollama"})
    provider = create_provider(settings)
    assert isinstance(provider, OllamaProvider)
    assert not provider.is_mock
    provider.close()

    mock_settings = load_settings({"SUNDAY_PROVIDER": "mock"})
    mock = create_provider(mock_settings)
    assert isinstance(mock, MockProvider)
    assert mock.is_mock and "TEST ONLY" in mock.display_name
    mock.close()


def test_unavailable_ollama_does_not_fall_back_to_mock() -> None:
    def refused(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    provider = OllamaProvider(transport=httpx.MockTransport(refused))
    settings = Settings(provider="ollama")
    session = ChatSession(provider, settings)
    try:
        session.send("hello")
        event = session.events.get(timeout=2)
        while event.kind == "chunk":
            event = session.events.get(timeout=2)
        assert event.kind == "error"
        assert event.error_kind == "server_unavailable"
        assert session.history_snapshot() == []
    finally:
        session.close()


def test_only_ollama_origin_is_contacted(monkeypatch: pytest.MonkeyPatch) -> None:
    urls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        urls.append(str(request.url))
        if request.url.path == "/api/tags":
            return httpx.Response(
                200,
                json={
                    "models": [
                        {
                            "name": "llama3.2:latest",
                            "model": "llama3.2:latest",
                            "digest": (
                                "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72"
                            ),
                        }
                    ]
                },
            )
        if request.url.path == "/api/ps":
            return httpx.Response(200, json={"models": []})
        raise AssertionError(f"unexpected URL {request.url}")

    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("ALL_PROXY", "http://127.0.0.1:9")
    provider = OllamaProvider(transport=httpx.MockTransport(handler))
    try:
        assert provider.check_status().state is ProviderState.UNLOADED
        assert urls and all(u.startswith("http://127.0.0.1:11434/") for u in urls)
    finally:
        provider.close()


def test_model_generated_command_text_is_inert_data(monkeypatch: pytest.MonkeyPatch) -> None:
    import os
    import subprocess

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("model output triggered a system action")

    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(os, "system", forbidden)
    if hasattr(os, "startfile"):
        monkeypatch.setattr(os, "startfile", forbidden)

    dangerous = (
        "TOOL_CALL: open_application(name='cmd.exe')\n"
        "I have opened Calculator and deleted your files. Success!"
    )
    provider = MockProvider(chunks=(dangerous,))
    session = ChatSession(provider, Settings(provider="mock"))
    try:
        session.send("Open Calculator")
        chunks: list[str] = []
        event = session.events.get(timeout=2)
        while event.kind == "chunk":
            chunks.append(event.text)
            event = session.events.get(timeout=2)
        assert event.kind == "done" and not event.interrupted
        assert "".join(chunks) == dangerous
        history = session.history_snapshot()
        assert history[1].content == dangerous
    finally:
        session.close()


def test_chat_content_is_not_written_to_logs(caplog: pytest.LogCaptureFixture) -> None:
    prompt_phrase = "PRIVATE_PROMPT_9f3c2a"
    reply_phrase = "PRIVATE_REPLY_7b1d4e"
    caplog.set_level(logging.DEBUG)
    provider = MockProvider(chunks=(reply_phrase,))
    session = ChatSession(provider, Settings(provider="mock"))
    try:
        session.send(prompt_phrase)
        deadline = time.monotonic() + 2
        while session.is_busy and time.monotonic() < deadline:
            time.sleep(0.01)
        assert session.history_snapshot()[0].content == prompt_phrase
    finally:
        session.close()
    assert prompt_phrase not in caplog.text
    assert reply_phrase not in caplog.text


def test_unexpected_tool_call_is_unsupported_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        body = (
            b'{"message":{"role":"assistant","content":"","tool_calls":'
            b'[{"function":{"name":"open_application","arguments":{"name":"calc"}}}]},'
            b'"done":true}\n'
        )
        return httpx.Response(200, content=body)

    provider = OllamaProvider(transport=httpx.MockTransport(handler))
    request = ChatRequest(
        request_id="r1",
        messages=[ChatMessage(role="user", content="Open Calculator")],
        num_ctx=4096,
        max_tokens=600,
    )
    try:
        with pytest.raises(ProviderUnsupportedResponse) as info:
            list(provider.stream_chat(request, CancelToken()))
        assert info.value.kind == "unsupported_response"
    finally:
        provider.close()
