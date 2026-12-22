"""Trusted, single-use, expiring approvals bound to one exact action.

Approvals live in memory only; no reusable credential is ever persisted.
Consumption and cancellation share one lock, so a cancelled task can never
consume an approval afterwards.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from sunday.core.errors import ApprovalError
from sunday.core.schemas import (
    ApprovalDecision,
    ApprovalOutcome,
    ApprovalRequest,
    canonical_args_hash,
    new_id,
)

DEFAULT_APPROVAL_TTL_SECONDS = 120.0
POLL_INTERVAL_SECONDS = 0.02


@dataclass
class _ApprovalState:
    request: ApprovalRequest
    outcome: ApprovalOutcome | None = None
    consumed: bool = False
    invalidated: bool = False


@dataclass
class ApprovalManager:
    clock: Callable[[], float] = time.monotonic
    ttl_seconds: float = DEFAULT_APPROVAL_TTL_SECONDS
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False)
    _states: dict[str, _ApprovalState] = field(default_factory=dict, init=False)
    _task_index: dict[str, set[str]] = field(default_factory=dict, init=False)

    def create(
        self,
        *,
        task_id: str,
        action_id: str,
        tool: str,
        summary: str,
        target: str,
        consequence: str,
        reason: str,
        args: dict[str, object],
        session_id: str,
    ) -> ApprovalRequest:
        request = ApprovalRequest(
            approval_id=new_id("apr"),
            task_id=task_id,
            action_id=action_id,
            tool=tool,
            summary=summary,
            target=target,
            consequence=consequence,
            reason=reason,
            canonical_args_hash=canonical_args_hash(args),
            session_id=session_id,
            expires_at_monotonic=self.clock() + self.ttl_seconds,
        )
        with self._lock:
            self._states[request.approval_id] = _ApprovalState(request=request)
            self._task_index.setdefault(task_id, set()).add(request.approval_id)
        return request

    def _get(self, approval_id: str) -> _ApprovalState:
        state = self._states.get(approval_id)
        if state is None:
            raise ApprovalError("Unknown approval.")
        return state

    def _expired(self, state: _ApprovalState) -> bool:
        return self.clock() >= state.request.expires_at_monotonic

    def decide(self, approval_id: str, outcome: ApprovalOutcome) -> ApprovalDecision:
        """Trusted UI decision. Only APPROVED or DENIED are accepted."""
        if outcome not in (ApprovalOutcome.APPROVED, ApprovalOutcome.DENIED):
            raise ApprovalError("Only an approved or denied decision is accepted.")
        with self._lock:
            state = self._get(approval_id)
            if state.invalidated:
                raise ApprovalError("This approval was cancelled.")
            if state.outcome is not None:
                raise ApprovalError("This approval was already decided.")
            if self._expired(state):
                state.outcome = ApprovalOutcome.EXPIRED
                raise ApprovalError("This approval expired.")
            state.outcome = outcome
            request = state.request
            return ApprovalDecision(
                approval_id=request.approval_id,
                task_id=request.task_id,
                action_id=request.action_id,
                outcome=outcome,
            )

    def wait_for_decision(
        self, approval_id: str, *, cancel: Callable[[], bool], timeout_seconds: float | None = None
    ) -> ApprovalOutcome:
        started = time.monotonic()
        with self._lock:
            state = self._get(approval_id)
        while True:
            with self._lock:
                if state.invalidated:
                    return ApprovalOutcome.CANCELLED
                if state.outcome is not None:
                    return state.outcome
                if self._expired(state):
                    state.outcome = ApprovalOutcome.EXPIRED
                    return state.outcome
            if cancel():
                self.invalidate_task(state.request.task_id, ApprovalOutcome.CANCELLED)
                continue
            if timeout_seconds is not None and time.monotonic() - started > timeout_seconds:
                return ApprovalOutcome.EXPIRED
            time.sleep(POLL_INTERVAL_SECONDS)

    def consume(self, approval_id: str, *, task_id: str, action_id: str, args_hash: str) -> None:
        """Atomically check binding and mark the approval used."""
        with self._lock:
            state = self._get(approval_id)
            request = state.request
            if state.consumed:
                raise ApprovalError("This approval was already used.")
            if state.invalidated:
                raise ApprovalError("This approval was cancelled.")
            if self._expired(state):
                state.outcome = ApprovalOutcome.EXPIRED
                raise ApprovalError("This approval expired.")
            if request.task_id != task_id or request.action_id != action_id:
                raise ApprovalError("This approval is bound to a different action.")
            if request.canonical_args_hash != args_hash:
                raise ApprovalError("The action arguments changed after approval.")
            if state.outcome != ApprovalOutcome.APPROVED:
                raise ApprovalError(f"Approval is not granted (outcome: {state.outcome}).")
            state.consumed = True

    def invalidate_task(
        self, task_id: str, outcome: ApprovalOutcome = ApprovalOutcome.CANCELLED
    ) -> int:
        """Invalidate all pending approvals of a task (cancel/expiry)."""
        invalidated = 0
        with self._lock:
            for approval_id in self._task_index.get(task_id, set()):
                state = self._states.get(approval_id)
                if state is None or state.consumed:
                    continue
                if not state.invalidated:
                    state.invalidated = True
                    invalidated += 1
                if state.outcome is None:
                    state.outcome = outcome
        return invalidated
