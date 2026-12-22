"""LM Studio provider: offline/mocked behaviour only (no live server, no model)."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator

import httpx
import pytest

from sunday.brain.providers.base import CancelToken, ChatMessage, ChatRequest, ProviderState
from sunday.brain.providers.lmstudio import LMStudioProvider
from sunday.core.config import validate_lmstudio_base_url, validate_lmstudio_model
from sunday.core.errors import (
    ModelMissingError,
    ProviderCancelled,
    ProviderHTTPError,
    ProviderProtocolError,
    ProviderTimeout,
    ProviderUnavailable,
    ProviderUnsupportedResponse,
)

MODEL = "huihui-qwen3-4b-instruct-2507-abliterated"
MODELS = {
    "data": [
        {"id": MODEL, "object": "model", "state": "loaded", "max_context_length": 8192},
        {"id": "another-local-model", "object": "model", "state": "not-loaded"},
    ]
}


def make_provider(
    handler: Callable[[httpx.Request], httpx.Response], *, model: str = MODEL
) -> LMStudioProvider:
    return LMStudioProvider(model=model, transport=httpx.MockTransport(handler))


def make_request(text: str = "Hello", *, schema: dict | None = None) -> ChatRequest:
    return ChatRequest(
        request_id="req-1",
        messages=[
            ChatMessage(role="system", content="You are SUNDAY."),
            ChatMessage(role="user", content=text),
        ],
        num_ctx=4096,
        max_tokens=600,
        temperature=0.0,
        seed=42,
        response_schema=schema,
    )


class ChunkStream(httpx.SyncByteStream):
    def __init__(self, chunks: list[bytes]) -> None:
        self._chunks = chunks

    def __iter__(self) -> Iterator[bytes]:
        yield from self._chunks


def sse(*records: dict | str) -> bytes:
    lines = []
    for record in records:
        if isinstance(record, str):
            lines.append(f"data: {record}\n\n")
        else:
            lines.append(f"data: {json.dumps(record)}\n\n")
    return "".join(lines).encode("utf-8")


def delta(content: str, *, finish: str | None = None) -> dict:
    return {
        "id": "chatcmpl-1",
        "object": "chat.completion.chunk",
        "choices": [{"index": 0, "delta": {"content": content}, "finish_reason": finish}],
    }


def sse_response(chunks: list[bytes], status: int = 200) -> httpx.Response:
    return httpx.Response(
        status, stream=ChunkStream(chunks), headers={"content-type": "text/event-stream"}
    )


def json_response(payload: dict, status: int = 200) -> httpx.Response:
    return httpx.Response(status, json=payload)


# --------------------------------------------------------------------------- discovery
def test_model_discovery_uses_native_state_endpoint() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        return json_response(MODELS)

    provider = make_provider(handler)
    try:
        models = provider.list_local_models()
    finally:
        provider.close()
    assert seen == ["/api/v0/models"]
    assert [m.id for m in models] == [MODEL, "another-local-model"]
    assert models[0].loaded is True
    assert models[1].loaded is False


def test_model_discovery_falls_back_to_openai_models_endpoint() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        if request.url.path == "/api/v0/models":
            return json_response({"error": "not found"}, status=404)
        return json_response({"data": [{"id": MODEL}]})

    provider = make_provider(handler)
    try:
        models = provider.list_local_models()
    finally:
        provider.close()
    assert seen == ["/api/v0/models", "/v1/models"]
    assert [m.id for m in models] == [MODEL]
    assert models[0].loaded is False


def test_status_ready_missing_and_unloaded() -> None:
    provider = make_provider(lambda request: json_response(MODELS))
    try:
        status = provider.check_status()
        assert status.state is ProviderState.READY
        assert status.model_loaded is True
    finally:
        provider.close()

    provider = make_provider(lambda request: json_response(MODELS), model="not-installed")
    try:
        assert provider.check_status().state is ProviderState.MODEL_MISSING
    finally:
        provider.close()

    unloaded = {"data": [{"id": MODEL, "state": "not-loaded"}]}
    provider = make_provider(lambda request: json_response(unloaded))
    try:
        status = provider.check_status()
        assert status.state is ProviderState.UNLOADED
        assert status.model_loaded is False
    finally:
        provider.close()


def test_server_unavailable_is_reported_not_raised_from_status() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    provider = make_provider(handler)
    try:
        status = provider.check_status()
    finally:
        provider.close()
    assert status.state is ProviderState.SERVER_UNAVAILABLE


def test_malformed_models_response_rejected() -> None:
    provider = make_provider(lambda request: json_response({"data": "nope"}))
    try:
        with pytest.raises(ProviderProtocolError):
            provider.list_local_models()
    finally:
        provider.close()


# --------------------------------------------------------------------------- generation
def test_streaming_text_generation() -> None:
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured.update(json.loads(request.content))
        return sse_response([sse(delta("Hel"), delta("lo"), delta("", finish="stop"), "[DONE]")])

    provider = make_provider(handler)
    try:
        text = "".join(provider.stream_chat(make_request("Hi"), CancelToken()))
    finally:
        provider.close()
    assert text == "Hello"
    assert captured["model"] == MODEL
    assert captured["stream"] is True
    assert captured["temperature"] == 0.0
    assert captured["seed"] == 42
    assert "tools" not in captured
    assert "response_format" not in captured


def test_structured_json_schema_generation() -> None:
    captured: dict = {}
    schema = {
        "type": "object",
        "additionalProperties": False,
        "required": ["kind"],
        "properties": {"kind": {"type": "string", "enum": ["chat", "action"]}},
    }

    def handler(request: httpx.Request) -> httpx.Response:
        captured.update(json.loads(request.content))
        return sse_response([sse(delta('{"kind":"chat"}'), "[DONE]")])

    provider = make_provider(handler)
    try:
        text = "".join(provider.stream_chat(make_request("Hi", schema=schema), CancelToken()))
    finally:
        provider.close()
    assert text == '{"kind":"chat"}'
    response_format = captured["response_format"]
    assert response_format["type"] == "json_schema"
    assert response_format["json_schema"]["strict"] is True
    assert response_format["json_schema"]["schema"] == schema


def test_tool_call_in_stream_is_rejected() -> None:
    record = {
        "choices": [
            {"index": 0, "delta": {"tool_calls": [{"id": "call_1"}]}, "finish_reason": "tool_calls"}
        ]
    }
    provider = make_provider(lambda request: sse_response([sse(record)]))
    try:
        with pytest.raises(ProviderUnsupportedResponse):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_malformed_stream_record_rejected() -> None:
    provider = make_provider(lambda request: sse_response([b"data: {not json\n\n"]))
    try:
        with pytest.raises(ProviderProtocolError):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_stream_without_terminator_rejected() -> None:
    provider = make_provider(lambda request: sse_response([sse(delta("partial"))]))
    try:
        with pytest.raises(ProviderProtocolError, match="terminator"):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_http_error_and_missing_model() -> None:
    provider = make_provider(lambda request: json_response({"error": "boom"}, status=500))
    try:
        with pytest.raises(ProviderHTTPError):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()

    provider = make_provider(lambda request: json_response({"error": "no model"}, status=404))
    try:
        with pytest.raises(ModelMissingError):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_timeout_is_typed() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow", request=request)

    provider = make_provider(handler)
    try:
        with pytest.raises(ProviderTimeout):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_connection_error_is_typed() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    provider = make_provider(handler)
    try:
        with pytest.raises(ProviderUnavailable):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_pre_cancelled_request_makes_no_http_call() -> None:
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        return sse_response([sse(delta("x"), "[DONE]")])

    provider = make_provider(handler)
    cancel = CancelToken()
    cancel.cancel()
    try:
        with pytest.raises(ProviderCancelled):
            list(provider.stream_chat(make_request(), cancel))
    finally:
        provider.close()
    assert calls == []


def test_cancellation_between_chunks_stops_generation() -> None:
    cancel = CancelToken()

    def handler(request: httpx.Request) -> httpx.Response:
        return sse_response([sse(delta("one")), sse(delta("two")), "[DONE]"])

    provider = make_provider(handler)
    try:
        stream = provider.stream_chat(make_request(), cancel)
        assert next(stream) == "one"
        cancel.cancel()
        with pytest.raises(ProviderCancelled):
            next(stream)
    finally:
        provider.close()


def test_redirect_is_rejected() -> None:
    provider = make_provider(
        lambda request: httpx.Response(307, headers={"location": "http://evil.example/"})
    )
    try:
        with pytest.raises(ProviderProtocolError, match="redirect"):
            list(provider.stream_chat(make_request(), CancelToken()))
    finally:
        provider.close()


def test_close_is_idempotent_and_blocks_further_use() -> None:
    provider = make_provider(lambda request: json_response(MODELS))
    provider.close()
    provider.close()
    with pytest.raises(ProviderUnavailable):
        provider.list_local_models()


# --------------------------------------------------------------------------- origin/model
@pytest.mark.parametrize(
    "bad",
    [
        "http://192.168.1.5:1234",
        "http://127.0.0.1:11434",
        "https://127.0.0.1:1234",
        "http://localhost:1234",
        "http://127.0.0.1:1234/v1",
        "http://user:pass@127.0.0.1:1234",
    ],
)
def test_external_or_wrong_origin_is_rejected(bad: str) -> None:
    with pytest.raises(ValueError):
        validate_lmstudio_base_url(bad)


def test_exact_loopback_origin_is_normalized() -> None:
    assert validate_lmstudio_base_url("http://127.0.0.1:1234/") == "http://127.0.0.1:1234"


@pytest.mark.parametrize("bad", ["", " ", "model/with/path", "http://x", "some-cloud-model"])
def test_invalid_model_selection_is_rejected(bad: str) -> None:
    with pytest.raises(ValueError):
        validate_lmstudio_model(bad)


def test_rejected_model_raises_at_construction() -> None:
    with pytest.raises(ProviderProtocolError):
        LMStudioProvider(model="bad/model")
