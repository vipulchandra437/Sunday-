"""Common local chat provider interface. No provider receives executors or OS handles."""

from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field


class ProviderState(StrEnum):
    SERVER_UNAVAILABLE = "server_unavailable"
    MODEL_MISSING = "model_missing"
    MODEL_UNVERIFIED = "model_unverified"
    UNLOADED = "unloaded"
    READY = "ready"
    ERROR = "error"


@dataclass(frozen=True)
class LocalModel:
    id: str
    digest: str | None
    loaded: bool


@dataclass(frozen=True)
class ProviderStatus:
    state: ProviderState
    detail: str
    latency_ms: float | None = None
    model_loaded: bool = False
    digest: str | None = None


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    request_id: str
    messages: list[ChatMessage]
    num_ctx: int = Field(ge=512, le=8192)
    max_tokens: int = Field(ge=1, le=1024)
    temperature: float = Field(default=0.3, ge=0.0, le=2.0)
    # Optional sampling seed for reproducible local generation (Ollama `seed`).
    seed: int | None = Field(default=None, ge=0, le=2**31 - 1)
    # Optional strict JSON schema for structured planning (Ollama `format`).
    response_schema: dict[str, Any] | None = None


class CancelToken:
    """Thread-safe cancellation flag shared with a running generation."""

    def __init__(self) -> None:
        self._event = threading.Event()

    def cancel(self) -> None:
        self._event.set()

    def is_cancelled(self) -> bool:
        return self._event.is_set()

    def wait(self, timeout: float) -> bool:
        return self._event.wait(timeout)


class ChatProvider(ABC):
    name: str = "provider"
    model: str = ""
    display_name: str = ""
    is_mock: bool = False

    @abstractmethod
    def list_local_models(self) -> list[LocalModel]:
        """Read-only local model metadata discovery."""

    @abstractmethod
    def check_status(self) -> ProviderStatus:
        """Health, model presence, local provenance and residency."""

    @abstractmethod
    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        """Yield text chunks. Must raise typed errors; never execute model output."""

    def close(self) -> None:  # noqa: B027 - optional hook; stateless providers need no cleanup
        """Release resources. Idempotent."""
