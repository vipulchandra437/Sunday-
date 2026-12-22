"""Explicitly test-only mock provider. Never selected as a silent fallback."""

from __future__ import annotations

from collections.abc import Iterator

from sunday.brain.providers.base import (
    CancelToken,
    ChatProvider,
    ChatRequest,
    LocalModel,
    ProviderState,
    ProviderStatus,
)
from sunday.core.errors import ProviderCancelled, ProviderError

DEFAULT_CHUNKS = (
    "Mock reply (TEST ONLY — no AI model): ",
    "SUNDAY Phase 1 provides text chat only. ",
    "I cannot open applications or control the computer.",
)
DEFAULT_STRUCTURED_REPLY = (
    '{"schema_version": 1, "kind": "chat", "message": '
    '"Mock structured reply (TEST ONLY): no AI model was used."}'
)


class MockProvider(ChatProvider):
    name = "mock"
    model = "mock"
    display_name = "Mock (TEST ONLY — no AI model)"
    is_mock = True

    def __init__(
        self,
        chunks: tuple[str, ...] = DEFAULT_CHUNKS,
        *,
        delay_seconds: float = 0.0,
        fail_with: ProviderError | None = None,
        fail_after_chunks: int | None = None,
        structured_reply: str | None = None,
    ) -> None:
        self._chunks = chunks
        self._delay = delay_seconds
        self._fail_with = fail_with
        self._fail_after = fail_after_chunks
        self._structured_reply = structured_reply

    def list_local_models(self) -> list[LocalModel]:
        return [LocalModel(id="mock", digest="mock", loaded=True)]

    def check_status(self) -> ProviderStatus:
        return ProviderStatus(
            state=ProviderState.READY,
            detail="Mock provider (TEST ONLY — no AI model).",
            latency_ms=0.0,
            model_loaded=True,
            digest="mock",
        )

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        if cancel.is_cancelled():
            raise ProviderCancelled("Generation cancelled.")
        if request.response_schema is not None:
            reply = (
                self._structured_reply
                if self._structured_reply is not None
                else DEFAULT_STRUCTURED_REPLY
            )
            yield reply
            return
        if self._fail_with is not None and self._fail_after is None:
            raise self._fail_with
        emitted = 0
        for chunk in self._chunks:
            if cancel.is_cancelled():
                raise ProviderCancelled("Generation cancelled.")
            if self._fail_with is not None and emitted == self._fail_after:
                raise self._fail_with
            if self._delay > 0 and cancel.wait(self._delay):
                raise ProviderCancelled("Generation cancelled.")
            yield chunk
            emitted += 1
        if (
            self._fail_with is not None
            and self._fail_after is not None
            and emitted <= self._fail_after
        ):
            raise self._fail_with
