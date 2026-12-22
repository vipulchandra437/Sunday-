"""Optional local LM Studio provider (OpenAI-compatible, loopback only).

Never the default provider, never falls back to another provider, never loads or
downloads a model, never changes LM Studio settings. It only talks to the local
server at http://127.0.0.1:1234 and rejects every other origin.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
from typing import Any

import httpx

from sunday.brain.providers.base import (
    CancelToken,
    ChatProvider,
    ChatRequest,
    LocalModel,
    ProviderState,
    ProviderStatus,
)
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

MAX_ERROR_BODY_BYTES = 2048
MODELS_PATH = "/v1/models"
NATIVE_MODELS_PATH = "/api/v0/models"
CHAT_PATH = "/v1/chat/completions"


class LMStudioProvider(ChatProvider):
    name = "lmstudio"
    is_mock = False

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:1234",
        model: str = "huihui-qwen3-4b-instruct-2507-abliterated",
        *,
        health_timeout: float = 5.0,
        request_timeout: float = 120.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        try:
            self.base_url = validate_lmstudio_base_url(base_url)
        except ValueError as exc:
            raise ProviderProtocolError(f"Rejected LM Studio origin: {exc}") from exc
        try:
            self.model = validate_lmstudio_model(model)
        except ValueError as exc:
            raise ProviderProtocolError(f"Rejected LM Studio model: {exc}") from exc
        self.display_name = f"LM Studio - {self.model}"
        self._health_timeout = health_timeout
        self._request_timeout = request_timeout
        # trust_env=False ignores HTTP(S)_PROXY/ALL_PROXY; redirects are never followed.
        self._client = httpx.Client(
            trust_env=False,
            follow_redirects=False,
            transport=transport,
            headers={"Accept": "application/json"},
        )
        self._closed = False

    def _timeout(self, seconds: float) -> httpx.Timeout:
        return httpx.Timeout(
            connect=min(5.0, seconds), read=seconds, write=min(10.0, seconds), pool=5.0
        )

    def _get_json(self, path: str) -> dict[str, Any]:
        if self._closed:
            raise ProviderUnavailable("Provider is closed.")
        try:
            response = self._client.get(
                f"{self.base_url}{path}", timeout=self._timeout(self._health_timeout)
            )
        except httpx.TimeoutException as exc:
            raise ProviderTimeout(f"Timeout calling LM Studio {path}.") from exc
        except httpx.ConnectError as exc:
            raise ProviderUnavailable(f"Could not connect to LM Studio {path}.") from exc
        except httpx.HTTPError as exc:
            raise ProviderUnavailable(f"LM Studio request failed for {path}.") from exc
        if 300 <= response.status_code < 400:
            raise ProviderProtocolError("LM Studio returned a redirect; redirects are rejected.")
        if response.status_code != 200:
            raise ProviderHTTPError(response.status_code)
        try:
            data = response.json()
        except (json.JSONDecodeError, ValueError) as exc:
            raise ProviderProtocolError("LM Studio returned malformed JSON.") from exc
        if not isinstance(data, dict):
            raise ProviderProtocolError("LM Studio returned an unexpected JSON shape.")
        return data

    def _entries(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        raw = payload.get("data")
        if not isinstance(raw, list):
            raise ProviderProtocolError("LM Studio models response has no data list.")
        entries: list[dict[str, Any]] = []
        for item in raw:
            if not isinstance(item, dict):
                raise ProviderProtocolError("LM Studio models list contains an invalid entry.")
            model_id = item.get("id")
            if not isinstance(model_id, str) or not model_id:
                raise ProviderProtocolError("LM Studio model entry has no id.")
            entries.append(item)
        return entries

    def list_local_models(self) -> list[LocalModel]:
        # The native endpoint reports residency; the OpenAI-compatible one may not.
        try:
            payload = self._get_json(NATIVE_MODELS_PATH)
        except ProviderHTTPError:
            payload = self._get_json(MODELS_PATH)
        models: list[LocalModel] = []
        for item in self._entries(payload):
            models.append(
                LocalModel(
                    id=str(item["id"]),
                    digest=None,
                    loaded=str(item.get("state", "")).lower() == "loaded",
                )
            )
        return models

    def check_status(self) -> ProviderStatus:
        started = time.perf_counter()
        try:
            models = self.list_local_models()
        except ProviderTimeout as exc:
            return ProviderStatus(
                state=ProviderState.ERROR,
                detail=f"Timed out checking LM Studio: {exc}",
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
            )
        except ProviderUnavailable as exc:
            return ProviderStatus(
                state=ProviderState.SERVER_UNAVAILABLE,
                detail=str(exc),
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
            )
        except (ProviderProtocolError, ProviderHTTPError) as exc:
            return ProviderStatus(
                state=ProviderState.ERROR,
                detail=str(exc),
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
            )
        latency_ms = round((time.perf_counter() - started) * 1000, 1)
        match = next((m for m in models if m.id == self.model), None)
        if match is None:
            return ProviderStatus(
                state=ProviderState.MODEL_MISSING,
                detail=f"Model '{self.model}' is not installed in LM Studio.",
                latency_ms=latency_ms,
            )
        if match.loaded:
            return ProviderStatus(
                state=ProviderState.READY,
                detail="Ready (model loaded in LM Studio).",
                latency_ms=latency_ms,
                model_loaded=True,
            )
        return ProviderStatus(
            state=ProviderState.UNLOADED,
            detail="Available but not loaded in LM Studio; load it in LM Studio first.",
            latency_ms=latency_ms,
            model_loaded=False,
        )

    def _stream_error(self, response: httpx.Response) -> None:
        raw = b""
        try:
            for chunk in response.iter_bytes():
                raw += chunk
                if len(raw) >= MAX_ERROR_BODY_BYTES:
                    break
        except httpx.HTTPError:
            raw = b""
        detail = ""
        try:
            parsed = json.loads(raw[:MAX_ERROR_BODY_BYTES].decode("utf-8", "replace"))
            if isinstance(parsed, dict):
                error = parsed.get("error")
                if isinstance(error, dict) and isinstance(error.get("message"), str):
                    detail = error["message"][:200]
                elif isinstance(error, str):
                    detail = error[:200]
        except (json.JSONDecodeError, ValueError):
            detail = ""
        if response.status_code == 404:
            raise ModelMissingError(f"Model '{self.model}' is not available in LM Studio.")
        raise ProviderHTTPError(response.status_code, detail)

    def _handle_record(self, raw_line: str) -> tuple[str, bool]:
        line = raw_line.strip()
        if not line or line.startswith(":"):
            return "", False
        if line.startswith("event:"):
            return "", False
        if not line.startswith("data:"):
            raise ProviderProtocolError("Unexpected SSE line from LM Studio.")
        data = line[len("data:") :].strip()
        if data == "[DONE]":
            return "", True
        try:
            record = json.loads(data)
        except json.JSONDecodeError as exc:
            raise ProviderProtocolError("Malformed JSON record in LM Studio stream.") from exc
        if not isinstance(record, dict):
            raise ProviderProtocolError("LM Studio stream record is not a JSON object.")
        error = record.get("error")
        if error:
            message = error.get("message") if isinstance(error, dict) else error
            raise ProviderProtocolError(f"LM Studio stream error: {str(message)[:200]}")
        choices = record.get("choices")
        if not isinstance(choices, list) or not choices:
            return "", False
        choice = choices[0]
        if not isinstance(choice, dict):
            raise ProviderProtocolError("LM Studio stream choice is malformed.")
        if choice.get("finish_reason") == "tool_calls":
            raise ProviderUnsupportedResponse(
                "LM Studio returned a tool call; SUNDAY never executes native tool calls."
            )
        delta = choice.get("delta")
        if not isinstance(delta, dict):
            return "", False
        if delta.get("tool_calls"):
            raise ProviderUnsupportedResponse(
                "LM Studio returned a tool call; SUNDAY never executes native tool calls."
            )
        content = delta.get("content")
        if content is not None and not isinstance(content, str):
            raise ProviderProtocolError("LM Studio stream content is not text.")
        return content or "", False

    def _payload(self, request: ChatRequest) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [m.model_dump() for m in request.messages],
            "stream": True,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        if request.seed is not None:
            payload["seed"] = request.seed
        if request.response_schema is not None:
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "sunday_response",
                    "strict": True,
                    "schema": request.response_schema,
                },
            }
        return payload

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        if cancel.is_cancelled():
            raise ProviderCancelled("Generation cancelled before request.")
        if self._closed:
            raise ProviderUnavailable("Provider is closed.")
        timeout = self._timeout(self._request_timeout)
        try:
            with self._client.stream(
                "POST",
                f"{self.base_url}{CHAT_PATH}",
                json=self._payload(request),
                timeout=timeout,
                headers={"Accept": "text/event-stream"},
            ) as response:
                if 300 <= response.status_code < 400:
                    raise ProviderProtocolError(
                        "LM Studio returned a redirect; redirects are rejected."
                    )
                if response.status_code != 200:
                    self._stream_error(response)
                done = False
                for line in response.iter_lines():
                    if cancel.is_cancelled():
                        raise ProviderCancelled("Generation cancelled.")
                    content, finished = self._handle_record(line)
                    if content:
                        yield content
                    if finished:
                        done = True
                        break
                if not done and not cancel.is_cancelled():
                    raise ProviderProtocolError("LM Studio stream ended without a terminator.")
        except httpx.TimeoutException as exc:
            raise ProviderTimeout("LM Studio request timed out.") from exc
        except httpx.ConnectError as exc:
            raise ProviderUnavailable("Could not connect to LM Studio.") from exc
        except httpx.HTTPError as exc:
            raise ProviderUnavailable("LM Studio request failed.") from exc

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._client.close()
