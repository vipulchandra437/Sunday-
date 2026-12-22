"""In-memory chat session: one active generation, cancellation, stale-event guards."""

from __future__ import annotations

import queue
import threading
import uuid
from dataclasses import dataclass, field

from sunday.brain.context import build_context
from sunday.brain.providers.base import (
    CancelToken,
    ChatMessage,
    ChatProvider,
    ChatRequest,
)
from sunday.core.config import Settings
from sunday.core.errors import (
    EmptyMessageError,
    ProviderCancelled,
    ProviderError,
    SessionBusyError,
    SundayError,
)

EVENT_QUEUE_MAXSIZE = 1024
CLOSE_JOIN_TIMEOUT_SECONDS = 2.0


@dataclass(frozen=True)
class SessionEvent:
    kind: str  # "chunk" | "done" | "error"
    request_id: str
    text: str = ""
    interrupted: bool = False
    error_kind: str = ""
    message: str = ""


@dataclass
class _ActiveGeneration:
    request_id: str
    cancel: CancelToken = field(default_factory=CancelToken)
    epoch: int = 0
    user_text: str = ""
    parts: list[str] = field(default_factory=list)
    thread: threading.Thread | None = None


class ChatSession:
    def __init__(self, provider: ChatProvider, settings: Settings) -> None:
        self._provider = provider
        self._settings = settings
        self._lock = threading.RLock()
        self._history: list[ChatMessage] = []
        self._active: _ActiveGeneration | None = None
        self._epoch = 0
        self._closed = False
        self.events: queue.Queue[SessionEvent] = queue.Queue(maxsize=EVENT_QUEUE_MAXSIZE)

    @property
    def provider(self) -> ChatProvider:
        return self._provider

    @property
    def settings(self) -> Settings:
        return self._settings

    @property
    def is_busy(self) -> bool:
        with self._lock:
            return self._active is not None

    def history_snapshot(self) -> list[ChatMessage]:
        with self._lock:
            return list(self._history)

    def send(self, text: str) -> str:
        if not text or not text.strip():
            raise EmptyMessageError("Type a message before sending.")
        with self._lock:
            if self._closed:
                raise SessionBusyError("SUNDAY is shutting down.")
            if self._active is not None:
                raise SessionBusyError("A reply is already being generated.")
            messages = build_context(
                self._settings.system_prompt,
                self._history,
                text,
                context_total_tokens=self._settings.context_total_tokens,
                output_reserve_tokens=self._settings.output_reserve_tokens,
            )
            request_id = uuid.uuid4().hex
            active = _ActiveGeneration(request_id=request_id, epoch=self._epoch, user_text=text)
            thread = threading.Thread(
                target=self._run,
                args=(active, messages),
                name=f"sunday-generation-{request_id[:8]}",
                daemon=True,
            )
            active.thread = thread
            self._active = active
            thread.start()
            return request_id

    def _put_event(self, event: SessionEvent) -> None:
        while not self._closed:
            try:
                self.events.put(event, timeout=0.5)
                return
            except queue.Full:
                continue

    def _is_stale(self, active: _ActiveGeneration) -> bool:
        return active.cancel.is_cancelled() or active.epoch != self._epoch

    def _run(self, active: _ActiveGeneration, messages: list[ChatMessage]) -> None:
        final_event: SessionEvent | None = None
        try:
            request = ChatRequest(
                request_id=active.request_id,
                messages=messages,
                num_ctx=self._settings.context_total_tokens,
                max_tokens=self._settings.output_reserve_tokens,
            )
            for chunk in self._provider.stream_chat(request, active.cancel):
                if self._is_stale(active):
                    raise ProviderCancelled("Generation cancelled.")
                if chunk:
                    active.parts.append(chunk)
                    self._put_event(
                        SessionEvent(kind="chunk", request_id=active.request_id, text=chunk)
                    )
            if self._is_stale(active):
                raise ProviderCancelled("Generation cancelled.")
            reply = "".join(active.parts)
            with self._lock:
                if active.epoch == self._epoch:
                    self._history.append(ChatMessage(role="user", content=active.user_text))
                    self._history.append(ChatMessage(role="assistant", content=reply))
                    limit = self._settings.max_history_turns * 2
                    while len(self._history) > limit:
                        del self._history[:2]
            final_event = SessionEvent(kind="done", request_id=active.request_id, interrupted=False)
        except ProviderCancelled:
            final_event = SessionEvent(kind="done", request_id=active.request_id, interrupted=True)
        except SundayError as exc:
            final_event = SessionEvent(
                kind="error",
                request_id=active.request_id,
                interrupted=bool(active.parts),
                error_kind=getattr(exc, "kind", type(exc).__name__),
                message=getattr(exc, "user_message", str(exc)),
            )
        except Exception:  # noqa: BLE001 - worker must report failure, never hang UI
            final_event = SessionEvent(
                kind="error",
                request_id=active.request_id,
                interrupted=bool(active.parts),
                error_kind="unexpected",
                message="Unexpected provider error.",
            )
        finally:
            with self._lock:
                if self._active is active:
                    self._active = None
            if final_event is not None and not self._closed:
                self._put_event(final_event)

    def cancel(self) -> bool:
        """Signal client-side cancellation. Does not claim server inference stopped."""
        with self._lock:
            if self._active is None:
                return False
            self._active.cancel.cancel()
            return True

    def clear(self) -> None:
        """Drop in-memory history and invalidate late responses from older requests."""
        with self._lock:
            self._epoch += 1
            self._history.clear()
            if self._active is not None:
                self._active.cancel.cancel()

    def close(self) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
            self._epoch += 1
            active = self._active
            if active is not None:
                active.cancel.cancel()
        self._provider.close()
        if active is not None and active.thread is not None:
            active.thread.join(timeout=CLOSE_JOIN_TIMEOUT_SECONDS)


def create_provider(settings: Settings) -> ChatProvider:
    """Create the explicitly configured provider. Never falls back to another provider."""
    if settings.provider == "mock":
        from sunday.brain.providers.mock import MockProvider

        return MockProvider()
    if settings.provider == "ollama":
        from sunday.brain.providers.ollama import OllamaProvider

        return OllamaProvider(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            health_timeout=settings.health_timeout_seconds,
            request_timeout=settings.request_timeout_seconds,
        )
    if settings.provider == "lmstudio":
        from sunday.brain.providers.lmstudio import LMStudioProvider

        return LMStudioProvider(
            base_url=settings.lmstudio_base_url,
            model=settings.lmstudio_model,
            health_timeout=settings.health_timeout_seconds,
            request_timeout=settings.request_timeout_seconds,
        )
    raise ProviderError("Unsupported provider configuration.")
