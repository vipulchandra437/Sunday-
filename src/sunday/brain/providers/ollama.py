"""Local Ollama provider: strict origin, verified model, safe NDJSON streaming."""

from __future__ import annotations

import codecs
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
from sunday.core.config import (
    VERIFIED_OLLAMA_MODELS,
    validate_ollama_base_url,
    validate_ollama_model,
)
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

KEEP_ALIVE = "5m"
MAX_ERROR_BODY_BYTES = 2048


class OllamaProvider(ChatProvider):
    name = "ollama"
    is_mock = False

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        model: str = "llama3.2:latest",
        *,
        health_timeout: float = 5.0,
        request_timeout: float = 120.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        try:
            self.base_url = validate_ollama_base_url(base_url)
        except ValueError as exc:
            raise ProviderProtocolError(f"Rejected Ollama origin: {exc}") from exc
        try:
            self.model = validate_ollama_model(model)
        except ValueError as exc:
            raise ModelNotVerifiedError(str(exc)) from exc
        self.display_name = f"Ollama · {self.model}"
        self._expected_digest_prefix = VERIFIED_OLLAMA_MODELS[self.model]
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
            raise ProviderTimeout(f"Timeout calling Ollama {path}.") from exc
        except httpx.ConnectError as exc:
            raise ProviderUnavailable(f"Could not connect to Ollama {path}.") from exc
        except httpx.HTTPError as exc:
            raise ProviderUnavailable(f"Ollama request failed for {path}.") from exc
        if 300 <= response.status_code < 400:
            raise ProviderProtocolError("Ollama returned a redirect; redirects are rejected.")
        if response.status_code != 200:
            raise ProviderHTTPError(response.status_code)
        try:
            data = response.json()
        except (json.JSONDecodeError, ValueError) as exc:
            raise ProviderProtocolError("Ollama returned malformed JSON.") from exc
        if not isinstance(data, dict):
            raise ProviderProtocolError("Ollama returned an unexpected JSON shape.")
        return data

    def list_local_models(self) -> list[LocalModel]:
        tags = self._get_json("/api/tags")
        raw_models = tags.get("models")
        if not isinstance(raw_models, list):
            raise ProviderProtocolError("Ollama /api/tags response has no models list.")

        loaded_ids: set[str] = set()
        ps = self._get_json("/api/ps")
        raw_running = ps.get("models", [])
        if not isinstance(raw_running, list):
            raise ProviderProtocolError("Ollama /api/ps response has an invalid models list.")
        for item in raw_running:
            if isinstance(item, dict):
                for key in ("name", "model"):
                    val = item.get(key)
                    if isinstance(val, str):
                        loaded_ids.add(val)

        models: list[LocalModel] = []
        for item in raw_models:
            if not isinstance(item, dict):
                raise ProviderProtocolError("Ollama /api/tags contains an invalid model entry.")
            model_id = item.get("model") or item.get("name")
            if not isinstance(model_id, str) or not model_id:
                raise ProviderProtocolError("Ollama /api/tags entry has no model name.")
            digest = item.get("digest")
            if digest is not None and not isinstance(digest, str):
                raise ProviderProtocolError("Ollama /api/tags entry has an invalid digest.")
            loaded = model_id in loaded_ids or item.get("name") in loaded_ids
            models.append(LocalModel(id=model_id, digest=digest, loaded=loaded))
        return models

    def check_status(self) -> ProviderStatus:
        started = time.perf_counter()
        try:
            models = self.list_local_models()
        except ProviderTimeout as exc:
            return ProviderStatus(
                state=ProviderState.ERROR,
                detail=f"Timed out checking Ollama: {exc}",
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
            )
        except ProviderUnavailable as exc:
            return ProviderStatus(
                state=ProviderState.SERVER_UNAVAILABLE,
                detail=str(exc),
                latency_ms=round((time.perf_counter() - started) * 1000, 1),
            )
        except ProviderProtocolError as exc:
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
                detail=f"Model '{self.model}' is not installed in Ollama.",
                latency_ms=latency_ms,
            )
        if not match.digest or not match.digest.startswith(self._expected_digest_prefix):
            got = (match.digest or "none")[:12]
            return ProviderStatus(
                state=ProviderState.MODEL_UNVERIFIED,
                detail=(
                    f"Model identity differs from the verified Phase 0.1 baseline "
                    f"(expected digest prefix {self._expected_digest_prefix}, got {got})."
                ),
                latency_ms=latency_ms,
                digest=match.digest,
            )
        if match.loaded:
            return ProviderStatus(
                state=ProviderState.READY,
                detail="Ready (model loaded in Ollama).",
                latency_ms=latency_ms,
                model_loaded=True,
                digest=match.digest,
            )
        return ProviderStatus(
            state=ProviderState.UNLOADED,
            detail="Available (model not loaded; first reply loads it).",
            latency_ms=latency_ms,
            model_loaded=False,
            digest=match.digest,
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
            if isinstance(parsed, dict) and isinstance(parsed.get("error"), str):
                detail = parsed["error"][:200]
        except (json.JSONDecodeError, ValueError):
            detail = ""
        if response.status_code == 404:
            raise ModelMissingError(f"Model '{self.model}' is not available in Ollama.")
        raise ProviderHTTPError(response.status_code, detail)

    def _handle_record(self, raw_line: bytes) -> tuple[str, bool]:
        try:
            record = json.loads(raw_line.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderProtocolError("Malformed JSON record in Ollama stream.") from exc
        if not isinstance(record, dict):
            raise ProviderProtocolError("Ollama stream record is not a JSON object.")
        if record.get("error"):
            raise ProviderProtocolError(f"Ollama stream error: {str(record['error'])[:200]}")
        message = record.get("message")
        if message is not None and not isinstance(message, dict):
            raise ProviderProtocolError("Ollama stream message is malformed.")
        if isinstance(message, dict):
            tool_calls = message.get("tool_calls")
            if tool_calls:
                raise ProviderUnsupportedResponse(
                    "Ollama returned a tool call; SUNDAY Phase 1 is text chat only."
                )
            content = message.get("content")
            if content is not None and not isinstance(content, str):
                raise ProviderProtocolError("Ollama stream content is not text.")
        else:
            content = ""
        if record.get("done_reason") == "tool_calls":
            raise ProviderUnsupportedResponse(
                "Ollama returned a tool call; SUNDAY Phase 1 is text chat only."
            )
        return content or "", record.get("done") is True

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        if cancel.is_cancelled():
            raise ProviderCancelled("Generation cancelled before request.")
        if self._closed:
            raise ProviderUnavailable("Provider is closed.")
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [m.model_dump() for m in request.messages],
            "stream": True,
            "keep_alive": KEEP_ALIVE,
            "options": {
                "num_ctx": request.num_ctx,
                "num_predict": request.max_tokens,
                "temperature": request.temperature,
                "think": False,
                **({"seed": request.seed} if request.seed is not None else {}),
            },
        }
        if request.response_schema is not None:
            payload["format"] = request.response_schema
        timeout = self._timeout(self._request_timeout)
        try:
            with self._client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=timeout,
                headers={"Accept": "application/x-ndjson"},
            ) as response:
                if 300 <= response.status_code < 400:
                    raise ProviderProtocolError(
                        "Ollama returned a redirect; redirects are rejected."
                    )
                if response.status_code != 200:
                    self._stream_error(response)
                yield from self._iter_stream(response, cancel)
        except ProviderCancelled:
            raise
        except (ModelMissingError, ModelNotVerifiedError, ProviderUnsupportedResponse):
            raise
        except (ProviderHTTPError, ProviderProtocolError):
            raise
        except httpx.TimeoutException as exc:
            raise ProviderTimeout("Timed out waiting for Ollama chat response.") from exc
        except httpx.ConnectError as exc:
            raise ProviderUnavailable("Could not connect to Ollama.") from exc
        except httpx.HTTPError as exc:
            if cancel.is_cancelled():
                raise ProviderCancelled("Generation cancelled.") from exc
            raise ProviderUnavailable("Ollama connection failed while streaming.") from exc

    def _iter_stream(self, response: httpx.Response, cancel: CancelToken) -> Iterator[str]:
        decoder = codecs.getincrementaldecoder("utf-8")("strict")
        buffer = ""
        done_seen = False

        def process_line(line: str) -> tuple[str, bool]:
            stripped = line.strip()
            if not stripped:
                return "", False
            content, done = self._handle_record(stripped.encode("utf-8"))
            return content, done

        try:
            for chunk in response.iter_bytes():
                if cancel.is_cancelled():
                    raise ProviderCancelled("Generation cancelled.")
                try:
                    buffer += decoder.decode(chunk)
                except UnicodeDecodeError as exc:
                    raise ProviderProtocolError("Invalid UTF-8 in Ollama stream.") from exc
                while "\n" in buffer:
                    if cancel.is_cancelled():
                        raise ProviderCancelled("Generation cancelled.")
                    line, buffer = buffer.split("\n", 1)
                    content, done = process_line(line.rstrip("\r"))
                    if content:
                        yield content
                    if cancel.is_cancelled():
                        raise ProviderCancelled("Generation cancelled.")
                    if done:
                        done_seen = True
                        break
                if done_seen:
                    break
            if not done_seen:
                if cancel.is_cancelled():
                    raise ProviderCancelled("Generation cancelled.")
                try:
                    buffer += decoder.decode(b"", final=True)
                except UnicodeDecodeError as exc:
                    raise ProviderProtocolError("Invalid UTF-8 at end of Ollama stream.") from exc
                if buffer.strip():
                    content, done = process_line(buffer.rstrip("\r"))
                    if content:
                        yield content
                    done_seen = done
        except httpx.TimeoutException as exc:
            raise ProviderTimeout("Timed out mid-stream from Ollama.") from exc
        except httpx.HTTPError as exc:
            if cancel.is_cancelled():
                raise ProviderCancelled("Generation cancelled.") from exc
            raise StreamIncompleteError("Connection dropped mid-stream from Ollama.") from exc
        if cancel.is_cancelled():
            raise ProviderCancelled("Generation cancelled.")
        if not done_seen:
            raise StreamIncompleteError("Ollama stream ended before completion.")

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._client.close()
