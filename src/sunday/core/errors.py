"""Typed SUNDAY errors. No error message may contain chat content or secrets."""

from __future__ import annotations


class SundayError(Exception):
    """Base class for all typed SUNDAY errors."""


class ConfigError(SundayError):
    """Invalid or unsafe configuration (rejected before any request)."""


class EmptyMessageError(SundayError):
    """The user tried to send an empty message."""


class SessionBusyError(SundayError):
    """A generation is already running."""


class ContextBudgetError(SundayError):
    """The current message cannot fit in the context budget."""


class ProviderError(SundayError):
    """Base class for provider failures. `kind` is stable for UI/tests."""

    kind = "provider_error"
    user_message = "The local model provider reported an error."

    def __init__(self, message: str = "", *, user_message: str | None = None) -> None:
        super().__init__(message)
        if user_message is not None:
            self.user_message = user_message


class ProviderUnavailable(ProviderError):
    kind = "server_unavailable"
    user_message = (
        "Ollama is not reachable at http://127.0.0.1:11434. Start Ollama and press Retry."
    )


class ProviderTimeout(ProviderError):
    kind = "timeout"
    user_message = "Ollama did not respond in time. Press Retry or try again."


class ModelMissingError(ProviderError):
    kind = "model_missing"
    user_message = "The required local model is not installed in Ollama."


class ModelNotVerifiedError(ProviderError):
    kind = "model_unverified"
    user_message = "The selected model is not an explicitly verified local model."


class ProviderProtocolError(ProviderError):
    kind = "invalid_response"
    user_message = "Ollama returned an invalid response."


class ProviderHTTPError(ProviderProtocolError):
    kind = "http_error"
    user_message = "Ollama returned an unexpected HTTP error."

    def __init__(self, status_code: int, detail: str = "") -> None:
        self.status_code = status_code
        message = f"Ollama returned HTTP {status_code}" + (f": {detail}" if detail else "")
        super().__init__(message, user_message=f"Ollama returned HTTP {status_code}.")


class StreamIncompleteError(ProviderProtocolError):
    kind = "stream_incomplete"
    user_message = "The reply stream ended unexpectedly before completion."


class ProviderUnsupportedResponse(ProviderError):
    kind = "unsupported_response"
    user_message = "The model returned a tool call. SUNDAY Phase 1 is text chat only."


class ProviderCancelled(ProviderError):
    kind = "cancelled"
    user_message = "Generation was cancelled."


class InvalidTransitionError(SundayError):
    """An invalid agent task state transition was attempted."""


class PlanValidationError(SundayError):
    """A structured action plan failed schema, graph or tool validation."""


class SemanticValidationError(SundayError):
    """A plan does not faithfully match the original user request."""


class PolicyBlockedError(SundayError):
    """A step or plan was prohibited by the deterministic safety policy."""


class ApprovalError(SundayError):
    """An approval was invalid, expired, reused, mismatched or cancelled."""


class ToolRegistryError(SundayError):
    """The tool registry rejected a tool definition or lookup."""


class ToolExecutionError(SundayError):
    """A simulated tool failed during execution."""


class ToolCancelled(SundayError):
    """A simulated tool was cancelled before completing."""


class ToolTimeout(SundayError):
    """A simulated tool exceeded its timeout."""


class MemoryGuardError(SundayError):
    """Too little free system memory is available for a local model call."""


class TaskBusyError(SundayError):
    """Another agent task is already active or the pending queue is full."""


class TaskCancelledError(SundayError):
    """The task was cancelled before the operation completed."""


class PlannerError(SundayError):
    """The structured planner produced no usable response."""


class UnknownToolError(ToolRegistryError):
    """A tool identifier is not registered."""


class DuplicateToolError(ToolRegistryError):
    """A tool identifier was registered twice."""


class ToolArgumentError(SundayError):
    """Tool arguments failed strict schema validation."""


class UnsupportedCapabilityError(SundayError):
    """The request requires a capability SUNDAY does not provide."""


class SimulationError(SundayError):
    """The simulated environment could not complete the action."""
