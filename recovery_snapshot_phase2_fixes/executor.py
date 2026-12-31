"""Simulated tool executor over the isolated environment."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import Any

from sunday.core.registry import ToolRegistry
from sunday.core.schemas import ActionStep, ToolResult, ToolStatus
from sunday.services.audit import redact_arguments
from sunday.tools.base import SimulationState


class SimulatedExecutor:
    """Runs one registered simulated tool. Never touches real OS resources."""

    def __init__(self, registry: ToolRegistry, state: SimulationState) -> None:
        self._registry = registry
        self._state = state
        self._in_flight = threading.Event()

    @property
    def in_flight(self) -> bool:
        return self._in_flight.is_set()

    def execute(
        self,
        step: ActionStep,
        task_id: str,
        *,
        resolved_args: dict[str, Any] | None = None,
        cancel: Callable[[], bool] = lambda: False,
    ) -> ToolResult:
        spec = self._registry.get(step.tool)
        raw_args = resolved_args if resolved_args is not None else step.args
        validated = self._registry.validate_args(step.tool, raw_args)
        redacted = redact_arguments(raw_args)
        common: dict[str, Any] = {
            "task_id": task_id,
            "action_id": step.action_id,
            "tool": step.tool,
            "args_redacted": redacted,
        }
        if cancel():
            return ToolResult(
                **common,
                status=ToolStatus.CANCELLED,
                message="The simulated action was cancelled before it ran.",
            )
        started = time.monotonic()
        self._in_flight.set()
        try:
            observation = spec.execute(self._state, validated)
        except ValueError as exc:
            return ToolResult(
                **common,
                status=ToolStatus.SIMULATED_FAILURE,
                message="The simulated action failed.",
                error=str(exc)[:500],
            )
        finally:
            self._in_flight.clear()
        elapsed = time.monotonic() - started
        if elapsed > spec.timeout_seconds:
            return ToolResult(
                **common,
                status=ToolStatus.TIMEOUT,
                message=f"The simulated action exceeded its {spec.timeout_seconds:.1f}s timeout.",
                observation=observation if isinstance(observation, dict) else {},
            )
        if cancel():
            return ToolResult(
                **common,
                status=ToolStatus.UNKNOWN_OUTCOME,
                message=(
                    "The simulated action was in flight when the task was cancelled, so its "
                    "outcome is unknown."
                ),
                observation=observation if isinstance(observation, dict) else {},
            )
        return ToolResult(
            **common,
            status=ToolStatus.SIMULATED_SUCCESS,
            message=f"Simulated: {spec.name.lower()}.",
            observation=observation if isinstance(observation, dict) else {},
        )
