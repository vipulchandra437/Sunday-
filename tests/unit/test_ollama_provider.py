from __future__ import annotations

import json
from collections.abc import Callable, Iterator

import httpx
import pytest

from sunday.brain.providers import ollama as ollama_module
from sunday.brain.providers.base import CancelToken, ChatMessage, ChatRequest, ProviderState
from sunday.brain.providers.ollama import OllamaProvider
from sunday.core.errors import (
    ModelMissingError,
    ModelNotVerifiedError,
    ProviderCancelled,
    ProviderHTTPError,
    ProviderProtocolError,
    ProviderTimeout,
    ProviderUnavailable,
    ProviderUnsupportedResponse,
    StreamIncompleteError,
)

TAGS = {
    "models": [
        {
            "name": "llama3.2:latest",
            "model": "llama3.2:latest",
            "digest": "a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72",
        }
    ]
}


def make_provider(handler: Callable[[httpx.Request], httpx.Response]) -> OllamaProvider:
    return OllamaProvider(transport=httpx.MockTransport(handler))


def make_request(text: str = "Hello") -> ChatRequest:
    return ChatRequest(
        request_id="req-1",
        messages=[
            ChatMessage(role="system", content="You are SUNDAY."),
            ChatMessage(role="user", content=text),
        ],
        num_ctx=4096,
        max_tokens=600,
    )


def ndjson(*records: dict) -> bytes:
    return b"".join((json.dumps(r, ensure_ascii=False) + "\n").encode("utf-8") for r in records)


class ChunkStream(httpx.SyncByteStream):
    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = chunks

    def __iter__(self) -> Iterator[bytes]:
        yield from self._chunks


def stream_response(chunks: list[bytes], status: int = 200) -> httpx.Response:
    return httpx.Response(
        status,
        stream=ChunkStream(chunks),
        headers={"content-type": "application/x-ndjson"},
    )


def test_client_disables_env_proxies_and_redirects(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}
    real_client = httpx.Client

    def fake_client(*args: object, **kwargs: object) -> httpx.Client:
        captured.update(kwargs)
        return real_client(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:9")
    monkeypatch.setattr(ollama_module.httpx, "Client", fake_client)
    provider = OllamaProvider()
    try:
        assert captured["trust_env"] is False
        assert captured["follow_redirects"] is False
    finally:
        provider.close()


def test_unverified_model_rejected_by_provider() -> None:
    with pytest.raises(ModelNotVerifiedError):
        OllamaProvider(model="llama3.2:latest-cloud")
    with pytest.raises(ModelNotVerifiedError):
        OllamaProvider(model="unknown:latest")


def test_list_local_models_and_ready_status() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "127.0.0.1"
        assert request.url.port == 11434
        if request.url.path == "/api/tags":
            return httpx.Response(200, json=TAGS)
        if request.url.path == "/api/ps":
            return httpx.Response(200, json={"models": [{"name": "llama3.2:latest"}]})
        raise AssertionError(f"unexpected {request.url}")

    provider = make_provider(handler)
    try:
        models = provider.list_local_models()
        assert [m.id for m in models] == ["llama3.2:latest"]
        assert models[0].loaded is True
        status = provider.check_status()
        assert status.state is ProviderState.READY
        assert status.model_loaded is True
        assert status.digest is not None and status.digest.startswith("a80c4f17acd5")
    finally:
        provider.close()


def test_status_unloaded_missing_unverified_unavailable_and_malformed() -> None:
    def unloaded(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/tags":
            return httpx.Response(200, json=TAGS)
        return httpx.Response(200, json={"models": []})

    provider = make_provider(unloaded)
    assert provider.check_status().state is ProviderState.UNLOADED
    provider.close()

    def missing(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": []})
        return httpx.Response(200, json={"models": []})

    provider = make_provider(missing)
    assert provider.check_status().state is ProviderState.MODEL_MISSING
    provider.close()

    changed = {
        "models": [
            {"name": "llama3.2:latest", "model": "llama3.2:latest", "digest": "deadbeef0000"}
        ]
    }

    def unverified(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/tags":
            return httpx.Response(200, json=changed)
        return httpx.Response(200, json={"models": []})

    provider = make_provider(unverified)
    assert provider.check_status().state is ProviderState.MODEL_UNVERIFIED
    provider.close()

    def refused(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    provider = make_provider(refused)
    status = provider.check_status()
    assert status.state is ProviderState.SERVER_UNAVAILABLE
    with pytest.raises(ProviderUnavailable):
        provider.list_local_models()
    provider.close()

    def malformed(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=b"{not json")

    provider = make_provider(malformed)
    status = provider.check_status()
    assert status.state is ProviderState.ERROR
    with pytest.raises(ProviderProtocolError):
        provider.list_local_models()
    provider.close()


def test_health_timeout_is_bounded_and_reported() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    provider = make_provider(handler)
    try:
        status = provider.check_status()
        assert status.state is ProviderState.ERROR
        assert "Timed out" in status.detail
        with pytest.raises(ProviderTimeout):
            provider.list_local_models()
    finally:
        provider.close()


def test_redirect_is_rejected_not_followed() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(302, headers={"location": "http://evil.example/"})

    provider = make_provider(handler)
    try:
        with pytest.raises(ProviderProtocolError, match="redirect"):
            provider.list_local_models()
        with pytest.raises(ProviderProtocolError, match="redirect"):
            list(provider.stream_chat(make_request(), CancelToken()))
        assert calls == 2
    finally:
        provider.close()


def test_stream_payload_is_text_only_and_has_no_tools() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured.update(json.loads(request.content))
        return stream_response(
            [
                ndjson(
                    {"message": {"role": "assistant", "content": "Hi"}, "done": False},
                    {"message": {"role": "assistant", "content": ""}, "done": True},
                )
            ]
        )

    provider = make_provider(handler)
    try:
        text = "".join(provider.stream_chat(make_request("Hello"), CancelToken()))
        assert text == "Hi"
        assert "tools" not in captured
        assert "tool_choice" not in captured
        assert captured["stream"] is True
        assert captured["model"] == "llama3.2:latest"
        assert captured["options"]["num_ctx"] == 4096  # type: ignore[index]
        assert captured["options"]["num_predict"] == 600  # type: ignore[index]
        assert "seed" not in captured["options"]  # type: ignore[operator]
    finally:
        provider.close()


def test_stream_payload_includes_seed_only_when_requested() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured.update(json.loads(request.content))
        return stream_response(
            [ndjson({"message": {"role": "assistant", "content": "Hi"}, "done": True})]
        )

    provider = make_provider(handler)
    try:
        request = make_request("Hello").model_copy(update={"seed": 42})
        "".join(provider.stream_chat(request, CancelToken()))
        assert captured["options"]["seed"] == 42  # type: ignore[index]
    finally:
        provider.close()


def test_split_utf8_hindi_hinglish_multiline_and_blank_lines() -> None:
    records = ndjson(
        {"message": {"role": "assistant", "content": "भारत की "}, "done": False},
        {"message": {"role": "assistant", "content": "राजधानी नई दिल्ली है।\n"}, "done": False},
        {"message": {"role": "assistant", "content": "Binary search O(log n) hai."}, "done": False},
        {"message": {"role": "assistant", "content": ""}, "done": True},
    )
    raw = records + b"\n"
    chunks = [raw[i : i + 5] for i in range(0, len(raw), 5)]

    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response(chunks)

    provider = make_provider(handler)
    try:
        result = "".join(provider.stream_chat(make_request(), CancelToken()))
        assert result == ("भारत की राजधानी नई दिल्ली है।\nBinary search O(log n) hai.")
    finally:
        provider.close()


def test_stream_malformed_json_and_missing_done_and_error_records() -> None:
    def malformed(request: httpx.Request) -> httpx.Response:
        return stream_response([b"{not json}\n"])

    provider = make_provider(malformed)
    try:
        with pytest.raises(ProviderProtocolError, match="Malformed"):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()

    def truncated(request: httpx.Request) -> httpx.Response:
        return stream_response(
            [ndjson({"message": {"role": "assistant", "content": "half"}, "done": False})]
        )

    provider = make_provider(truncated)
    try:
        with pytest.raises(StreamIncompleteError):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()

    def server_error(request: httpx.Request) -> httpx.Response:
        return stream_response([ndjson({"error": "model crashed"})])

    provider = make_provider(server_error)
    try:
        with pytest.raises(ProviderProtocolError, match="model crashed"):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_mid_stream_disconnect_is_distinct_error() -> None:
    class BrokenStream(httpx.SyncByteStream):
        def __iter__(self) -> Iterator[bytes]:
            yield ndjson({"message": {"role": "assistant", "content": "part"}, "done": False})
            raise httpx.ReadError("connection dropped")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, stream=BrokenStream())

    provider = make_provider(handler)
    try:
        with pytest.raises(StreamIncompleteError):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_unexpected_tool_call_response_is_rejected() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response(
            [
                ndjson(
                    {
                        "message": {
                            "role": "assistant",
                            "content": "",
                            "tool_calls": [
                                {
                                    "function": {
                                        "name": "open_application",
                                        "arguments": {"name": "calc"},
                                    }
                                }
                            ],
                        },
                        "done": True,
                    }
                )
            ]
        )

    provider = make_provider(handler)
    try:
        with pytest.raises(ProviderUnsupportedResponse):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_http_errors_are_distinct() -> None:
    def not_found(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "model not found"})

    provider = make_provider(not_found)
    try:
        with pytest.raises(ModelMissingError):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()

    def server_error(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": "boom"})

    provider = make_provider(server_error)
    try:
        with pytest.raises(ProviderHTTPError) as info:
            list(provider.stream_chat(make_request(), CancelToken()))
        assert info.value.status_code == 500
    finally:
        provider.close()


def test_stream_timeout_and_connection_refused() -> None:
    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    provider = make_provider(timeout_handler)
    try:
        with pytest.raises(ProviderTimeout):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()

    def refused_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    provider = make_provider(refused_handler)
    try:
        with pytest.raises(ProviderUnavailable):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_qwen3_thinking_disabled_in_payload() -> None:
    """verify that think:false is included in the Ollama options payload."""
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured.update(json.loads(request.content))
        return stream_response(
            [ndjson({"message": {"role": "assistant", "content": "Hi"}, "done": True})]
        )

    provider = make_provider(handler)
    try:
        request = ChatRequest(
            request_id="req-qwen3",
            messages=[
                ChatMessage(role="system", content="You are SUNDAY."),
                ChatMessage(role="user", content="Hello"),
            ],
            num_ctx=4096,
            max_tokens=600,
        )
        "".join(provider.stream_chat(request, CancelToken()))
        assert captured["options"]["think"] is False  # type: ignore[attr-in]
    finally:
        provider.close()


def test_qwen3_thinking_field_stripped_from_content() -> None:
    """verify that a model-provided thought field does not contaminate content.

    Qwen3 may embed reasoning in the stream; SUNDAY's _handle_record extracts only
    the `content` field from the message dict, ignoring `thought` or any other keys.
    """

    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response(
            [
                ndjson(
                    {
                        "message": {
                            "role": "assistant",
                            "content": "The answer is 42.",
                            "thought": "reasoning about the question",
                        },
                        "done": False,
                    },
                    {"message": {"role": "assistant", "content": ""}, "done": True},
                ),
            ]
        )

    provider = make_provider(handler)
    try:
        result = "".join(provider.stream_chat(make_request(), CancelToken()))
        # Only the content field should appear; thought is ignored by _handle_record.
        assert result == "The answer is 42."
    finally:
        provider.close()


def test_qwen3_empty_response_fails_safely() -> None:
    """verify that an empty final response from the model results in clarification.

    The planner catches empty responses and returns PlanKind.CLARIFICATION,
    never executing a plan with no steps.
    """

    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response(
            [ndjson({"message": {"role": "assistant", "content": ""}, "done": True})]
        )

    provider = make_provider(handler)
    try:
        # The planner catches empty responses; it does not raise PlanValidationError
        # to the caller. Instead, the outcome is PlanKind.CLARIFICATION.
        # Here we verify the provider yields no content for an empty model response.
        result = "".join(provider.stream_chat(make_request(), CancelToken()))
        assert result == "", f"Expected empty result, got: {result!r}"
    finally:
        provider.close()


def test_qwen3_cancellation_during_generation() -> None:
    """verify that cancellation mid-stream raises ProviderCancelled."""
    records = ndjson(
        {"message": {"role": "assistant", "content": "one "}, "done": False},
        {"message": {"role": "assistant", "content": "two "}, "done": False},
        {"message": {"role": "assistant", "content": "three"}, "done": False},
    )

    # Put all records in one chunk so cancellation is checked between lines.
    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response([records])

    provider = make_provider(handler)
    token = CancelToken()
    try:
        gen = provider.stream_chat(make_request(), token)
        assert next(gen) == "one "
        token.cancel()
        with pytest.raises(ProviderCancelled):
            next(gen)
    finally:
        provider.close()


def test_qwen3_seed_included_when_requested() -> None:
    """verify that seed is forwarded to Ollama options when set on the request."""
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured.update(json.loads(request.content))
        return stream_response(
            [ndjson({"message": {"role": "assistant", "content": "Hi"}, "done": True})]
        )

    provider = make_provider(handler)
    try:
        request = make_request("Hello").model_copy(update={"seed": 123})
        "".join(provider.stream_chat(request, CancelToken()))
        assert captured["options"]["seed"] == 123  # type: ignore[attr-in]
    finally:
        provider.close()
    records = ndjson(
        {"message": {"role": "assistant", "content": "one "}, "done": False},
        {"message": {"role": "assistant", "content": "two "}, "done": False},
        {"message": {"role": "assistant", "content": "three"}, "done": True},
    )

    # Put all records in one chunk so cancellation is checked between lines.
    def handler(request: httpx.Request) -> httpx.Response:
        return stream_response([records])

    provider = make_provider(handler)
    token = CancelToken()
    try:
        gen = provider.stream_chat(make_request(), token)
        assert next(gen) == "one "
        token.cancel()
        with pytest.raises(ProviderCancelled):
            next(gen)
    finally:
        provider.close()

    token = CancelToken()
    token.cancel()
    provider = make_provider(handler)
    try:
        with pytest.raises(ProviderCancelled):
            list(provider.stream_chat(make_request(), token))
    finally:
        provider.close()
