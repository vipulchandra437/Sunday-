"""Independent verification of simulated results against the environment.

Verification re-reads the simulated environment; it never trusts the
executor's success message. A mutating verifier ignores the executor's
observation entirely.
"""

from __future__ import annotations

from typing import Any

from sunday.core.registry import ToolRegistry
from sunday.core.schemas import ActionStep, ToolResult, VerificationResult
from sunday.tools.base import SimulationState


class IndependentVerifier:
    def __init__(self, registry: ToolRegistry, state: SimulationState) -> None:
        self._registry = registry
        self._state = state

    def verify(
        self,
        step: ActionStep,
        result: ToolResult,
        *,
        resolved_args: dict[str, Any] | None = None,
    ) -> VerificationResult:
        spec = self._registry.get(step.tool)
        raw_args = resolved_args if resolved_args is not None else step.args
        try:
            validated = self._registry.validate_args(step.tool, raw_args)
            ok, observed, message = spec.verify(self._state, validated, result.observation)
        except Exception as exc:  # noqa: BLE001 - verification failure must never crash the task
            return VerificationResult(
                action_id=step.action_id,
                verified=False,
                expected=result.observation,
                observed={},
                message=f"Verification could not be completed: {exc}"[:500],
            )
        return VerificationResult(
            action_id=step.action_id,
            verified=bool(ok),
            expected=result.observation,
            observed=observed,
            message=str(message)[:500],
        )
