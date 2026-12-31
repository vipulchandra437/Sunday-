"""Agent orchestration: one active task, validated state machine, truthful outcomes.

Pipeline: request -> intent -> (deterministic plan | structured planner) -> schema
validation -> semantic validation -> independent policy -> trusted approvals ->
simulated execution -> independent verification -> redacted activity -> response.
"""

from __future__ import annotations

import queue
import re
import threading
import time
from collections import deque
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from sunday.brain.context import build_context
from sunday.brain.providers.base import CancelToken, ChatMessage, ChatProvider, ChatRequest
from sunday.core.approval import ApprovalManager
from sunday.core.config import Settings
from sunday.core.errors import (
    ApprovalError,
    EmptyMessageError,
    InvalidTransitionError,
    ProviderCancelled,
    SundayError,
    TaskBusyError,
)
from sunday.core.executor import SimulatedExecutor
from sunday.core.intent import analyze, mentioned_apps
from sunday.core.planner import (
    MAX_PLANNER_CALLS,
    StructuredPlanner,
    bind_implicit_browser_tabs,
    resolve_step_args,
)
from sunday.core.policy import SafetyEngine
from sunday.core.registry import ToolRegistry, build_default_registry
from sunday.core.resources import ResourceGuard, ResourceLevel
from sunday.core.schemas import (
    ActionPlan,
    ActionStep,
    AgentEvent,
    ApprovalOutcome,
    DetectedCommand,
    IntentCategory,
    IntentResult,
    PermissionLevel,
    PlanKind,
    SemanticValidationResult,
    StepRecord,
    StepStatus,
    TaskRecord,
    TaskState,
    ToolStatus,
    canonical_args_hash,
    new_id,
)
from sunday.core.semantic_validator import clarification_question, validate_plan
from sunday.core.verification import IndependentVerifier
from sunday.services.audit import ActivityLog
from sunday.tools.base import Note, SimulationState, normalize_virtual_path

MAX_PENDING_TASKS = 2
TIMEOUT_MESSAGE = "This request took too long and was stopped. Nothing was executed."
IN_FLIGHT_CANCEL_MESSAGE = (
    "Cancelled while a simulated step was in flight, so its outcome is unknown. "
    "Any earlier verified results are preserved; nothing was retried and no rollback is claimed."
)
IN_FLIGHT_TIMEOUT_MESSAGE = (
    "The deadline expired while a simulated step was in flight, so its outcome is unknown. "
    "Any earlier verified results are preserved; nothing was retried and no rollback is claimed."
)
TASK_DEADLINE_SECONDS = 120.0
CLARIFICATION_TTL_SECONDS = 120.0
EVENT_QUEUE_MAXSIZE = 1024


@dataclass(frozen=True)
class _PendingClarification:
    task_id: str
    generation: int
    expires_at: float
    original_text: str
    intent: IntentResult
    operation: str | None = None
    missing_argument: str | None = None


TERMINAL_STATES: frozenset[TaskState] = frozenset(
    {
        TaskState.COMPLETED,
        TaskState.PARTIAL,
        TaskState.FAILED,
        TaskState.BLOCKED,
        TaskState.CANCELLED,
        TaskState.EXPIRED,
        TaskState.UNKNOWN_OUTCOME,
        TaskState.WAITING_CLARIFICATION,
    }
)

VALID_TRANSITIONS: dict[TaskState, frozenset[TaskState]] = {
    TaskState.IDLE: frozenset({TaskState.INTERPRETING, TaskState.CANCELLED, TaskState.FAILED}),
    TaskState.INTERPRETING: frozenset(
        {
            TaskState.PLANNING,
            TaskState.VALIDATING,
            TaskState.WAITING_CLARIFICATION,
            TaskState.COMPLETED,
            TaskState.BLOCKED,
            TaskState.FAILED,
            TaskState.CANCELLED,
        }
    ),
    TaskState.PLANNING: frozenset(
        {
            TaskState.VALIDATING,
            TaskState.WAITING_CLARIFICATION,
            TaskState.COMPLETED,
            TaskState.BLOCKED,
            TaskState.FAILED,
            TaskState.CANCELLED,
        }
    ),
    TaskState.VALIDATING: frozenset(
        {
            TaskState.WAITING_APPROVAL,
            TaskState.WAITING_CLARIFICATION,
            TaskState.SIMULATING,
            TaskState.BLOCKED,
            TaskState.FAILED,
            TaskState.CANCELLED,
        }
    ),
    TaskState.WAITING_APPROVAL: frozenset(
        {
            TaskState.SIMULATING,
            TaskState.BLOCKED,
            TaskState.CANCELLED,
            TaskState.EXPIRED,
            TaskState.FAILED,
        }
    ),
    TaskState.WAITING_CLARIFICATION: frozenset(),
    TaskState.SIMULATING: frozenset(
        {
            TaskState.VERIFYING,
            TaskState.PARTIAL,
            TaskState.FAILED,
            TaskState.CANCELLED,
            TaskState.EXPIRED,
            TaskState.UNKNOWN_OUTCOME,
        }
    ),
    TaskState.VERIFYING: frozenset(
        {
            TaskState.SIMULATING,
            TaskState.COMPLETED,
            TaskState.PARTIAL,
            TaskState.FAILED,
            TaskState.CANCELLED,
            TaskState.EXPIRED,
            TaskState.UNKNOWN_OUTCOME,
        }
    ),
    TaskState.COMPLETED: frozenset(),
    TaskState.PARTIAL: frozenset(),
    TaskState.FAILED: frozenset(),
    TaskState.BLOCKED: frozenset(),
    TaskState.CANCELLED: frozenset(),
    TaskState.EXPIRED: frozenset(),
    TaskState.UNKNOWN_OUTCOME: frozenset(),
}


def apply_transition(task: TaskRecord, new_state: TaskState) -> None:
    """Enforce the task state machine (pure, testable)."""
    allowed = VALID_TRANSITIONS.get(task.state, frozenset())
    if new_state not in allowed:
        raise InvalidTransitionError(
            f"Cannot move task from {task.state.value} to {new_state.value}."
        )
    task.state = new_state


class AgentTaskManager:
    def __init__(
        self,
        settings: Settings,
        provider: ChatProvider,
        *,
        registry: ToolRegistry | None = None,
        state: SimulationState | None = None,
        approvals: ApprovalManager | None = None,
        activity: ActivityLog | None = None,
        planner: StructuredPlanner | None = None,
        clock: Callable[[], float] = time.monotonic,
        task_deadline_seconds: float = TASK_DEADLINE_SECONDS,
        max_pending: int = MAX_PENDING_TASKS,
        session_id: str | None = None,
        resource_guard: Any | None = None,
    ) -> None:
        self._settings = settings
        self._provider = provider
        self._registry = registry or build_default_registry()
        self._state = state or SimulationState()
        self._approvals = approvals or ApprovalManager(clock=clock)
        self._activity = activity or ActivityLog()
        self._planner = planner or StructuredPlanner(provider, settings, self._registry)
        self._resources = resource_guard or ResourceGuard()
        self._safety = SafetyEngine(self._registry)
        self._executor = SimulatedExecutor(self._registry, self._state)
        self._verifier = IndependentVerifier(self._registry, self._state)
        self._clock = clock
        self._deadline_seconds = task_deadline_seconds
        self._max_pending = max_pending
        self._session_id = session_id or new_id("ses")

        self._lock = threading.RLock()
        self._pending: deque[tuple[TaskRecord, list[ChatMessage]]] = deque()
        self._active: TaskRecord | None = None
        self._worker: threading.Thread | None = None
        self._generation = 0
        self._closed = False
        self._cancel = threading.Event()
        self._cancel_token = CancelToken()
        self._pending_clarification: _PendingClarification | None = None
        self._deadline_expired = threading.Event()
        self.events: queue.Queue[AgentEvent] = queue.Queue(maxsize=EVENT_QUEUE_MAXSIZE)

    # ------------------------------------------------------------------ public
    @property
    def is_busy(self) -> bool:
        with self._lock:
            return self._active is not None or bool(self._pending)

    @property
    def active_task(self) -> TaskRecord | None:
        with self._lock:
            return self._active

    @property
    def simulation_state(self) -> SimulationState:
        return self._state

    def submit(self, text: str, history: Sequence[ChatMessage] = ()) -> TaskRecord:
        if not text or not text.strip():
            raise EmptyMessageError("Type a message before sending.")
        with self._lock:
            if self._closed:
                raise TaskBusyError("SUNDAY is shutting down.")
            if len(self._pending) >= self._max_pending:
                raise TaskBusyError("The agent queue is full; wait for the current task.")
            self._generation += 1
            now = self._clock()
            task = TaskRecord(
                task_id=new_id("task"),
                generation=self._generation,
                request_text=text.strip()[:4000],
                created_at=now,
                deadline_at=now + self._deadline_seconds,
            )
            self._pending.append((task, list(history)))
            self._ensure_worker_locked()
            return task

    def decide_approval(self, approval_id: str, outcome: ApprovalOutcome) -> None:
        with self._lock:
            task = self._active
        if task is not None and task.state in TERMINAL_STATES:
            # A finished task can never be authorized, even before its approvals are purged.
            raise ApprovalError("This task has already finished.")
        self._approvals.decide(approval_id, outcome)

    def cancel(self) -> bool:
        with self._lock:
            task = self._active
            if task is None:
                return False
            self._cancel.set()
            self._cancel_token.cancel()
            self._approvals.invalidate_task(task.task_id)
            return True

    def clear(self) -> None:
        self.cancel()
        with self._lock:
            self._pending.clear()
            self._pending_clarification = None
        self._drain_events()
        if not self.is_busy:
            self._state.reset()

    def reset_simulation(self) -> None:
        with self._lock:
            if self.is_busy:
                raise TaskBusyError("Cannot reset the simulation while a task is running.")
            self._state.reset()

    def activity_snapshot(self) -> list[Any]:
        return self._activity.snapshot()

    def clear_activity(self) -> None:
        self._activity.clear()

    def close(self) -> None:
        self.cancel()
        with self._lock:
            if self._closed:
                return
            self._closed = True
            self._pending.clear()
            self._pending_clarification = None
            worker = self._worker
        if worker is not None:
            worker.join(timeout=2.0)

    # ------------------------------------------------------------------ worker
    def _ensure_worker_locked(self) -> None:
        if self._worker is None or not self._worker.is_alive():
            self._worker = threading.Thread(
                target=self._worker_loop, name="sunday-agent", daemon=True
            )
            self._worker.start()

    def _worker_loop(self) -> None:
        while True:
            with self._lock:
                if self._closed or not self._pending:
                    self._worker = None
                    return
                task, history = self._pending.popleft()
                self._active = task
                self._cancel.clear()
                self._cancel_token = CancelToken()
            try:
                self._run_task(task, history)
            finally:
                with self._lock:
                    self._active = None

    def _run_task(self, task: TaskRecord, history: list[ChatMessage]) -> None:
        self._deadline_expired.clear()
        timer = threading.Timer(
            max(0.0, task.deadline_at - self._clock()), self._on_deadline, args=(task,)
        )
        timer.daemon = True
        timer.start()
        try:
            self._pipeline(task, history)
        except ProviderCancelled:
            if task.state in TERMINAL_STATES:
                return  # already expired by the deadline
            if self._deadline_expired.is_set():
                self._finish(task, TaskState.EXPIRED, TIMEOUT_MESSAGE)
            else:
                self._finish(
                    task, TaskState.CANCELLED, "Cancelled. No further simulated actions ran."
                )
        except SundayError as exc:
            self._finish(task, TaskState.FAILED, f"The task failed: {exc}", error=str(exc)[:1000])
        except Exception:  # noqa: BLE001 - the worker must never die silently
            self._finish(task, TaskState.FAILED, "Unexpected agent error.", error="unexpected")
        finally:
            timer.cancel()
            self._approvals.invalidate_task(task.task_id)

    def _on_deadline(self, task: TaskRecord) -> None:
        """Expire the visible task at the deadline, then ask the provider to stop.

        Worker ownership is retained until the provider actually returns; this only
        publishes the truthful terminal state and signals cancellation.
        """
        with self._lock:
            token = self._cancel_token
            active = self._active
        if active is not task:
            return  # a stale timer from an older task
        self._deadline_expired.set()
        if token is not None:
            token.cancel()
        if self._executor.in_flight:
            self._finish(task, TaskState.UNKNOWN_OUTCOME, IN_FLIGHT_TIMEOUT_MESSAGE)
        else:
            self._finish(task, TaskState.EXPIRED, TIMEOUT_MESSAGE)
        # Immediate: do not wait for provider or worker cleanup.
        self._approvals.invalidate_task(task.task_id)

    # ------------------------------------------------------------------ pipeline
    def _pipeline(self, task: TaskRecord, history: list[ChatMessage]) -> None:
        self._transition(task, TaskState.INTERPRETING)
        intent = self._resolve_clarification(task) or analyze(task.request_text)
        task.intent = intent
        if self._cancel.is_set():
            return self._finish(task, TaskState.CANCELLED, "Cancelled.")

        if intent.category == IntentCategory.CANCEL:
            return self._finish(task, TaskState.CANCELLED, "There was no running task to cancel.")
        if intent.category == IntentCategory.CLARIFICATION:
            return self._clarify(task, intent.ambiguity or "Please clarify the request.")
        problems = [command.problem for command in intent.commands if command.problem]
        if problems:
            detail = "; ".join(problem for problem in problems if problem)
            return self._finish(task, TaskState.FAILED, f"I cannot do that: {detail}", error=detail)

        request_decision = self._safety.evaluate_request(task.request_text)
        if request_decision is not None:
            return self._finish(
                task, TaskState.BLOCKED, request_decision.reason, error=request_decision.reason
            )

        if intent.category == IntentCategory.CHAT:
            return self._run_chat(task, history)

        plan: ActionPlan | None = None
        if intent.commands:
            plan = self._plan_from_commands(intent.commands)
        else:
            resource = self._resources.sample()
            if resource.level is ResourceLevel.CRITICAL:
                return self._finish(task, TaskState.FAILED, resource.detail, error="low_memory")
            self._transition(task, TaskState.PLANNING)
            outcome = self._planner.propose(
                task.request_text,
                intent.tool_categories,
                history=tuple(history),
                cancel=self._cancel_token,
            )
            if task.state in TERMINAL_STATES:
                return  # expired while planning; a late reply cannot revive it
            if self._cancel.is_set():
                return self._finish(task, TaskState.CANCELLED, "Cancelled while planning.")
            if self._clock() >= task.deadline_at:
                return self._finish(
                    task,
                    TaskState.EXPIRED,
                    TIMEOUT_MESSAGE,
                )
            if outcome.kind == PlanKind.CHAT:
                if intent.category in (IntentCategory.ACTION, IntentCategory.MULTI_ACTION):
                    # No tool ran, so the model text is not evidence of a completed action.
                    from sunday.core.intent import detect_language

                    language = detect_language(task.request_text)
                    truthful = {
                        "en": (
                            "I cannot perform that action with the available tools, and "
                            "nothing was executed. Could you clarify what you want?"
                        ),
                        "hi": (
                            "मैं यह काम उपलब्ध टूल से नहीं कर सकता और कुछ भी निष्पादित नहीं हुआ। "
                            "कृपया स्पष्ट करें कि आप क्या चाहते हैं?"
                        ),
                        "hinglish": (
                            "Main yeh kaam available tools se nahi kar sakta aur kuch bhi "
                            "execute nahi hua. Aap kya karna chahte hain?"
                        ),
                    }[language]
                    return self._clarify(task, truthful)
                return self._finish(task, TaskState.COMPLETED, outcome.message or "")
            if outcome.kind in (PlanKind.CLARIFICATION, PlanKind.UNSUPPORTED):
                return self._clarify(task, outcome.message or "Please clarify the request.")
            plan = outcome.plan
            if plan is None:
                return self._clarify(task, "I could not build a safe plan. Please rephrase.")
            # Bounded semantic repair: one corrected plan, never beyond two model calls.
            preview = validate_plan(plan, task.request_text, self._registry, intent=intent)
            if (
                not preview.ok
                and not preview.prohibited
                and outcome.attempts < MAX_PLANNER_CALLS
                and not self._cancel.is_set()
            ):
                repair = self._planner.propose(
                    task.request_text,
                    intent.tool_categories,
                    history=tuple(history),
                    cancel=self._cancel_token,
                    feedback="; ".join(preview.problems[:3]),
                    max_attempts=1,
                )
                if (
                    repair.plan is not None
                    and validate_plan(
                        repair.plan, task.request_text, self._registry, intent=intent
                    ).ok
                ):
                    plan = repair.plan
            if self._cancel.is_set():
                return self._finish(task, TaskState.CANCELLED, "Cancelled while planning.")

        # Trusted dependency binding: a later read/summarize of "the tab" is wired to
        # the tab the preceding open/search step creates, never to a guessed literal id
        # the user explicitly named.
        bind_implicit_browser_tabs(plan, set(self._state.tabs), task.request_text)

        self._transition(task, TaskState.VALIDATING)
        task.plan = plan
        task.steps = [
            StepRecord(action_id=step.action_id, tool=step.tool, summary=step.summary)
            for step in plan.steps
        ]
        task.summary = "; ".join(step.summary for step in plan.steps)[:500]
        semantic = validate_plan(plan, task.request_text, self._registry, intent=intent)
        decisions = self._safety.scan_plan(plan, semantic=semantic, state=self._state)
        for record, decision in zip(task.steps, decisions, strict=True):
            record.permission = decision.level
            record.policy_reason = decision.reason

        block = self._safety.first_block(decisions)
        if block is not None and (semantic.ok or semantic.prohibited):
            self._emit_step_records(task)
            return self._finish(
                task, TaskState.BLOCKED, f"Blocked: {block.reason}", error=block.reason
            )
        if not semantic.ok:
            # Unjustified or mismatched plans are never simulated; ask instead of guessing.
            self._emit_step_records(task)
            return self._clarify(task, self._semantic_question(semantic, task.request_text))

        missing = self._preflight_resources(plan)
        if missing is not None:
            self._emit_step_records(task)
            return self._finish(
                task, TaskState.FAILED, f"I cannot run that: {missing}", error=missing
            )

        self._emit_step_records(task)
        if any(decision.level == PermissionLevel.CONFIRM for decision in decisions):
            self._transition(task, TaskState.WAITING_APPROVAL)
            for record, decision in zip(task.steps, decisions, strict=True):
                if decision.level != PermissionLevel.CONFIRM:
                    continue
                if self._cancel.is_set():
                    return self._finish(task, TaskState.CANCELLED, "Cancelled before approval.")
                outcome = self._request_approval(task, record)
                record.approval_outcome = outcome
                if outcome == ApprovalOutcome.DENIED:
                    return self._finish(
                        task, TaskState.BLOCKED, "You denied the action. Nothing was simulated."
                    )
                if outcome == ApprovalOutcome.EXPIRED:
                    return self._finish(
                        task, TaskState.EXPIRED, "The approval expired. Nothing was simulated."
                    )
                if outcome != ApprovalOutcome.APPROVED:
                    return self._finish(
                        task, TaskState.CANCELLED, "Cancelled while waiting for approval."
                    )
                record.status = StepStatus.APPROVED
            self._transition(task, TaskState.SIMULATING)
        else:
            self._transition(task, TaskState.SIMULATING)
        self._simulate(task, plan)

    def _run_chat(self, task: TaskRecord, history: list[ChatMessage]) -> None:
        """Ordinary conversation: one plain generation, no tool catalog, no plan."""
        messages = build_context(
            self._settings.system_prompt,
            history,
            task.request_text,
            context_total_tokens=self._settings.context_total_tokens,
            output_reserve_tokens=self._settings.output_reserve_tokens,
        )
        request = ChatRequest(
            request_id=task.task_id,
            messages=messages,
            num_ctx=self._settings.context_total_tokens,
            max_tokens=min(self._settings.output_reserve_tokens, 600),
        )
        parts: list[str] = []
        for chunk in self._provider.stream_chat(request, self._cancel_token):
            if self._cancel.is_set():
                return self._finish(
                    task, TaskState.CANCELLED, "Cancelled while generating a reply."
                )
            parts.append(chunk)
        reply = "".join(parts).strip()
        # Determine appropriate finish message based on reply content
        if not reply:
            # Model did not respond - provide helpful fallback
            reply = "I'm having trouble responding to that request. Please try again."
        elif "cannot" in reply.lower() or "unable" in reply.lower() or "sorry" in reply.lower():
            # Model indicated it cannot perform the request
            pass  # Keep the model's own message

        self._finish(task, TaskState.COMPLETED, reply)

    def _plan_from_commands(self, commands: list[DetectedCommand]) -> ActionPlan:
        steps: list[ActionStep] = []
        for command in commands:
            spec = self._registry.get(command.tool)
            target = ", ".join(f"{key}={value}" for key, value in command.args.items())
            steps.append(
                ActionStep(
                    action_id=new_id("act"),
                    tool=command.tool,
                    args=command.args,
                    summary=(f"{spec.name} ({target})" if target else spec.name)[:300],
                )
            )
        return ActionPlan(plan_id=new_id("plan"), steps=steps)

    def _simulate(self, task: TaskRecord, plan: ActionPlan) -> None:
        outputs: dict[int, dict[str, Any]] = {}
        failed: set[str] = set()
        verified_any = False
        failed_any = False
        unknown = False
        semantic = validate_plan(plan, task.request_text, self._registry, intent=task.intent)
        if not semantic.ok:
            detail = semantic.problems[0] if semantic.problems else "semantic validation failed"
            return self._finish(task, TaskState.BLOCKED, f"Blocked: {detail}", error=detail)
        for index, step in enumerate(plan.steps, start=1):
            record = task.steps[index - 1]
            if self._deadline_expired.is_set() or self._clock() >= task.deadline_at:
                # Mutation boundary: an expired task never starts another operation.
                record.status = StepStatus.CANCELLED
                done = sum(1 for item in task.steps if item.result is not None)
                return self._finish(
                    task,
                    TaskState.EXPIRED,
                    f"Stopped before step {index}: the deadline expired. "
                    + (
                        f"{done} completed step(s) are recorded."
                        if done
                        else "Nothing was executed."
                    ),
                )
            if self._cancel.is_set():
                record.status = StepStatus.CANCELLED
                return self._finish(
                    task, TaskState.CANCELLED, "Cancelled. Verified simulated steps are kept above."
                )
            if self._clock() > task.deadline_at:
                return self._finish(task, TaskState.EXPIRED, "The task deadline expired.")
            if any(dependency in failed for dependency in step.depends_on):
                record.status = StepStatus.SKIPPED
                failed.add(step.action_id)
                self._emit_step(task, index, record, "Skipped: an earlier required step failed.")
                continue
            if task.state == TaskState.VERIFYING:
                self._transition(task, TaskState.SIMULATING)
            # Re-evaluate policy against current simulated state before every step.
            fresh = self._safety.evaluate_step(step, semantic=semantic, state=self._state)
            if fresh.level == PermissionLevel.BLOCK:
                record.status = StepStatus.BLOCKED
                return self._finish(
                    task, TaskState.BLOCKED, f"Blocked: {fresh.reason}", error=fresh.reason
                )
            if fresh.level == PermissionLevel.CONFIRM and record.approval_id is None:
                record.status = StepStatus.BLOCKED
                detail = "A consequential action changed after approval and needs confirmation."
                return self._finish(task, TaskState.BLOCKED, f"Blocked: {detail}", error=detail)
            if fresh.level != record.permission:
                record.permission = fresh.level
                record.policy_reason = fresh.reason
            if record.permission == PermissionLevel.CONFIRM:
                approval_id = record.approval_id
                if approval_id is None:
                    record.status = StepStatus.BLOCKED
                    detail = "A consequential action needs confirmation."
                    return self._finish(task, TaskState.BLOCKED, f"Blocked: {detail}", error=detail)
                try:
                    self._approvals.consume(
                        approval_id,
                        task_id=task.task_id,
                        action_id=step.action_id,
                        args_hash=canonical_args_hash(step.args),
                    )
                except ApprovalError as exc:
                    record.status = StepStatus.BLOCKED
                    return self._finish(task, TaskState.BLOCKED, f"Blocked: {exc}", error=str(exc))
            resolved = resolve_step_args(step.args, outputs)

            def _expired() -> bool:
                return (
                    self._deadline_expired.is_set()
                    or self._cancel.is_set()
                    or self._clock() >= task.deadline_at
                )

            result = self._executor.execute(
                step, task.task_id, resolved_args=resolved, cancel=_expired
            )
            record.result = result
            if result.status == ToolStatus.CANCELLED:
                record.status = StepStatus.CANCELLED
                if self._deadline_expired.is_set() or self._clock() >= task.deadline_at:
                    return self._finish(task, TaskState.EXPIRED, TIMEOUT_MESSAGE)
                return self._finish(task, TaskState.CANCELLED, "Cancelled during a simulated step.")
            if result.status == ToolStatus.UNKNOWN_OUTCOME:
                record.status = StepStatus.FAILED
                if task.state in TERMINAL_STATES:
                    return  # the deadline already published the uncertain outcome
                if self._deadline_expired.is_set() or self._clock() >= task.deadline_at:
                    return self._finish(task, TaskState.UNKNOWN_OUTCOME, IN_FLIGHT_TIMEOUT_MESSAGE)
                return self._finish(task, TaskState.UNKNOWN_OUTCOME, IN_FLIGHT_CANCEL_MESSAGE)
            if task.state in TERMINAL_STATES:
                return  # a late result cannot revive a task already finished by its deadline
            self._transition(task, TaskState.VERIFYING)
            verification = self._verifier.verify(step, result, resolved_args=resolved)
            record.verification = verification
            if result.status == ToolStatus.SIMULATED_SUCCESS and verification.verified:
                record.status = StepStatus.VERIFIED
                outputs[index] = result.observation
                verified_any = True
                self._emit_step(task, index, record, "Verified.")
            else:
                record.status = StepStatus.FAILED
                failed.add(step.action_id)
                failed_any = True
                if result.status == ToolStatus.TIMEOUT:
                    unknown = True
                self._emit_step(task, index, record, verification.message or "Failed.")
            self._activity_record(
                task,
                capability=step.tool,
                permission=record.permission.value if record.permission else "",
                verification="verified" if record.status == StepStatus.VERIFIED else "not verified",
                status=record.status.value,
            )
        if unknown:
            return self._finish(
                task,
                TaskState.UNKNOWN_OUTCOME,
                "A simulated step timed out, so its outcome is unknown. Earlier verified results "
                "are preserved; nothing was retried.",
            )
        if failed_any:
            if verified_any:
                return self._finish(
                    task,
                    TaskState.PARTIAL,
                    "Partially completed: some simulated steps were verified; failed steps were "
                    "not retried.",
                )
            return self._finish(
                task, TaskState.FAILED, "The simulated task failed; nothing was verified."
            )
        return self._finish(
            task,
            TaskState.COMPLETED,
            "Simulation completed successfully. No real system changes were made.",
        )

    # ------------------------------------------------------------------ helpers
    def _request_approval(self, task: TaskRecord, record: StepRecord) -> ApprovalOutcome:
        step = next(step for step in task.plan.steps if step.action_id == record.action_id)  # type: ignore[union-attr]
        spec = self._registry.get(step.tool)
        target = ", ".join(
            f"{key}={value}" for key, value in step.args.items() if not isinstance(value, dict)
        )
        request = self._approvals.create(
            task_id=task.task_id,
            action_id=step.action_id,
            tool=step.tool,
            summary=record.summary or spec.name,
            target=target,
            consequence=f"In the simulation only: {spec.description}",
            reason=record.policy_reason or "Consequential action requires confirmation.",
            args=step.args,
            session_id=self._session_id,
        )
        record.approval_id = request.approval_id
        self._emit(
            task,
            "approval",
            message=f"Approval required: {request.summary}",
            data=request.model_dump(),
        )
        return self._approvals.wait_for_decision(request.approval_id, cancel=self._cancel.is_set)

    def _preflight_resources(self, plan: ActionPlan) -> str | None:
        """Static, side-effect-free availability check for simulated resources.

        Resources created by an earlier step of the same plan are considered available;
        genuinely dynamic arguments ($ref) are deferred to runtime validation.
        """
        from sunday.tools.mock_files import move_target, rename_target
        from sunday.tools.mock_notes import resolve_note_title

        notes = set(self._state.notes)
        files = set(self._state.files)
        tabs = set(self._state.tabs)
        for step in plan.steps:
            title = step.args.get("title")
            path = step.args.get("path")
            if step.tool in {
                "file.create",
                "file.read",
                "file.trash",
                "file.rename",
                "file.move",
            } and isinstance(path, str):
                try:
                    path = normalize_virtual_path(path)
                except ValueError as exc:
                    return str(exc)
            if step.tool == "note.create" and isinstance(title, str):
                notes.add(title)
            elif step.tool == "note.read" and isinstance(title, str):
                probe = SimulationState()
                probe.notes = {name: Note(name, "") for name in notes}
                try:
                    resolve_note_title(probe, title)
                except ValueError as exc:
                    return str(exc)
            elif step.tool == "file.create" and isinstance(path, str):
                files.add(path)
            elif step.tool in ("file.read", "file.trash") and isinstance(path, str):
                if path not in files:
                    return f"File {path!r} does not exist."
                if step.tool == "file.trash":
                    files.discard(path)
            elif step.tool == "file.rename" and isinstance(path, str):
                if path not in files:
                    return f"File {path!r} does not exist."
                new_name = step.args.get("new_name")
                if isinstance(new_name, str):
                    target = rename_target(path, new_name)
                    if target in files:
                        return f"Virtual file {target} already exists."
                    files.discard(path)
                    files.add(target)
            elif step.tool == "file.move" and isinstance(path, str):
                if path not in files:
                    return f"File {path!r} does not exist."
                destination = step.args.get("destination")
                if isinstance(destination, str):
                    try:
                        destination = normalize_virtual_path(destination)
                    except ValueError as exc:
                        return str(exc)
                    target = move_target(path, destination)
                    if target in files:
                        return f"Virtual file {target} already exists."
                    files.discard(path)
                    files.add(target)
            elif step.tool in ("browser.read", "browser.summarize"):
                tab_id = step.args.get("tab_id")
                if isinstance(tab_id, str) and tab_id not in tabs:
                    return f"Browser tab {tab_id!r} does not exist."
            # browser.open/browser.search create a tab with a runtime-generated id;
            # typed $ref dependencies resolve that id at execution, never by guessing.
        return None

    def _semantic_question(self, semantic: SemanticValidationResult, request_text: str) -> str:
        question = clarification_question(request_text, semantic.problems)
        if question:
            return question
        problems = "; ".join(semantic.problems[:3])
        return (
            f"I want to be sure before simulating anything: {problems}. "
            "Please rephrase the request or name the exact target."
        )

    def _transition(self, task: TaskRecord, new_state: TaskState) -> None:
        apply_transition(task, new_state)
        self._emit(task, "state", state=new_state, message=f"Status: {new_state.value}")

    def _finish(
        self,
        task: TaskRecord,
        state: TaskState,
        message: str,
        *,
        error: str | None = None,
    ) -> None:
        if task.state in TERMINAL_STATES:
            return
        try:
            self._transition(task, state)
        except InvalidTransitionError:
            task.state = state  # terminal safety net; the pipeline never executes afterwards
        task.final_message = message[:4000]
        task.error = error[:1000] if error else None
        self._activity_record(
            task,
            capability="task finished",
            permission="",
            verification="",
            status=state.value,
        )
        self._emit(task, "final", state=state, message=message)

    def _clarify(self, task: TaskRecord, message: str) -> None:
        if task.state not in TERMINAL_STATES:
            try:
                self._transition(task, TaskState.WAITING_CLARIFICATION)
            except InvalidTransitionError:
                task.state = TaskState.WAITING_CLARIFICATION
        task.final_message = message[:4000]
        if task.intent is not None:
            _operation, _missing = self._pending_operation(task.request_text)
            with self._lock:
                self._pending_clarification = _PendingClarification(
                    task_id=task.task_id,
                    generation=task.generation,
                    expires_at=self._clock() + CLARIFICATION_TTL_SECONDS,
                    original_text=task.request_text,
                    intent=task.intent,
                    operation=_operation,
                    missing_argument=_missing,
                )
        self._emit(task, "final", state=TaskState.WAITING_CLARIFICATION, message=message)

    @staticmethod
    def _path_like(answer: str) -> bool:
        """A path or filename is never an application identifier."""
        return bool(re.search(r"[\\/]|\.[A-Za-z0-9]{1,5}$", answer.strip()))

    @staticmethod
    def _unrelated_answer(answer: str) -> bool:
        """Does this look like a new question/request rather than a note title?"""
        from sunday.core.intent import _QUOTES

        if _QUOTES.fullmatch(answer.strip()):
            return False  # an explicitly quoted title is always a title
        if "?" in answer:
            return True
        if re.search(
            r"(?:kholo|karo|\u0916\u094b\u0932\u094b|\u0915\u0930\u094b)\s*[.!]?\s*$", answer, re.I
        ):
            return True
        return bool(
            re.match(
                r"\s*(?:what|how|why|when|where|who|open|close|list|show|delete|set|change|"
                r"kya|kaise|kyun|kaun|kitna|kitni|kholo|band|banao|likho|abhi|aap|kitne|"
                r"baje|hain|ho|\u0905\u092d\u0940|\u0906\u092a|\u0915\u094d\u092f\u093e|"
                r"\u0915\u0948\u0938\u0947|\u0915\u093f\u0924\u0928\u0947|\u092c\u091c\u0947|"
                r"\u0939\u0948\u0902|\u0939\u094b|\u0916\u094b\u0932\u094b|\u0915\u0930\u094b)\b",
                answer,
                re.I,
            )
        )

    @staticmethod
    def _clause_is_active(clause: str) -> bool:
        lowered = clause.casefold()
        if re.search(
            r"note|\u0928\u094b\u091f|file|\u092b\u093c\u093e\u0907\u0932|\u092b\u093e\u0907\u0932"
            r"|browser|web|url|tab|search|volume|brightness|\u0906\u0935\u093e\u091c\u093c|\u092c\u094d\u0930\u093e\u0907\u091f\u0928\u0947\u0938",
            lowered,
        ):
            return True
        return bool(
            re.search(
                r"open|launch|start|kholo|khol|\u0916\u094b\u0932\u094b|\u091a\u093e\u0932\u0942",
                lowered,
            )
        ) and bool(mentioned_apps(clause))

    @staticmethod
    def _compound_pending(text: str) -> bool:
        """Does the pending request ask for more than one operation instance?"""
        from sunday.core.intent import action_clauses

        active = [
            clause for clause in action_clauses(text) if AgentTaskManager._clause_is_active(clause)
        ]
        if len(active) >= 2:
            return True
        lowered = text.casefold()
        families = set()
        if mentioned_apps(text) and re.search(
            r"open|launch|start|kholo|khol|\u0916\u094b\u0932\u094b|\u091a\u093e\u0932\u0942",
            lowered,
        ):
            families.add("app")
        if re.search(r"note|\u0928\u094b\u091f", lowered):
            families.add("note")
        if re.search(r"file|\u092b\u093c\u093e\u0907\u0932|\u092b\u093e\u0907\u0932", lowered):
            families.add("file")
        if re.search(r"browser|web|url|tab|search|https?://", lowered):
            families.add("browser")
        if re.search(
            r"volume|brightness|\u0906\u0935\u093e\u091c\u093c|\u092c\u094d\u0930\u093e\u0907\u091f\u0928\u0947\u0938",
            lowered,
        ):
            families.add("setting")
        return len(families) >= 2

    @staticmethod
    def _pending_operation(text: str) -> tuple[str | None, str | None]:
        """Trusted request interpretation: (operation, missing argument) or (None, None)."""
        lowered = text.casefold()
        if re.search(
            r"file|\u092b\u093c\u093e\u0907\u0932|\u092b\u093e\u0907\u0932", lowered
        ) and re.search(
            r"read|open|padho|\u092a\u0922\u093c\u094b|kholo|\u0916\u094b\u0932\u094b", lowered
        ):
            return "file.read", "path"
        if re.search(r"note|\u0928\u094b\u091f", lowered):
            if re.search(r"write|create|likho|likha|banao|\u092c\u0928\u093e\u0913", lowered):
                return "note.create", "title"
            if re.search(
                r"read|open|padho|\u092a\u0922\u093c\u094b|kholo|\u0916\u094b\u0932\u094b", lowered
            ):
                return "note.read", "title"
        if re.search(
            r"app|application|open|launch|kholo|\u0916\u094b\u0932\u094b|brave|notepad|calculator",
            lowered,
        ):
            return "app.open", "app_id"
        return None, None

    def _resolve_clarification(self, task: TaskRecord) -> IntentResult | None:
        with self._lock:
            pending = self._pending_clarification
            self._pending_clarification = None
        if pending is None or self._clock() > pending.expires_at:
            return None
        answer = task.request_text.strip().strip(".!?। ")
        if not answer:
            return None
        lower = pending.original_text.casefold()
        if pending.operation is None or pending.missing_argument is None:
            return None  # never guess an operation from the answer
        if pending.operation in (
            "note.read",
            "note.create",
            "file.read",
        ) and self._compound_pending(pending.original_text):
            if self._unrelated_answer(answer):
                return None  # a genuine new request is handled independently
            # Compound request: never execute a fragment of the original plan.
            return IntentResult(
                category=IntentCategory.CLARIFICATION,
                normalized_text=task.request_text,
                ambiguity=(
                    "I can't safely apply that answer to the whole request. "
                    "Please restate the complete request with the missing information."
                ),
                restrictions=list(pending.intent.restrictions),
                tool_categories=list(pending.intent.tool_categories),
                reason="Compound clarification requires restatement.",
            )
        if pending.operation == "file.read":
            if re.search(r"^(?:open|launch|start|kholo|\u0916\u094b\u0932\u094b)", answer, re.I):
                return None  # a genuine new application-open request, not a file path
            # Don't treat unrelated chat/greetings as a file path answer.
            # A real file answer is usually a path/name; a greeting is a short sentence.
            answer_intent = analyze(answer)
            if answer_intent.category == IntentCategory.CHAT and not re.search(
                r"[/\\.]|\.(?:txt|md|py|json|csv|log|yaml|yml|toml|ini|cfg)\b", answer
            ):
                # Allow single-token names (could be a filename); reject multi-word chat.
                if len(answer.split()) > 1:
                    return None
            return IntentResult(
                category=IntentCategory.ACTION,
                normalized_text=task.request_text,
                commands=[
                    DetectedCommand(
                        tool="file.read", args={"path": answer}, source_text=answer[:200]
                    )
                ],
                restrictions=list(pending.intent.restrictions),
                tool_categories=list(pending.intent.tool_categories),
                reason="Resolved clarification follow-up.",
            )

        def resolved(tool: str, args: dict) -> IntentResult:
            return IntentResult(
                category=IntentCategory.ACTION,
                normalized_text=task.request_text,
                commands=[DetectedCommand(tool=tool, args=args, source_text=answer[:200])],
                restrictions=list(pending.intent.restrictions),
                tool_categories=list(pending.intent.tool_categories),
                reason="Resolved clarification follow-up.",
            )

        # The pending operation decides: a file request never becomes an app open.
        file_pending = bool(re.search(r"file|फ़ाइल|फाइल", lower)) and not re.search(
            r"app|application|brave|notepad|calculator|ऐप", lower
        )
        if (
            pending.operation in (None, "app.open")
            and not file_pending
            and re.search(r"(?:open|launch|start|kholo|khol|खोलो|खोल|चालू)", lower)
        ):
            apps = mentioned_apps(answer)
            if len(apps) == 1 and not self._path_like(answer):
                return resolved("app.open", {"app_id": apps[0]})
        if re.search(r"note|नोट", lower) and re.search(
            r"read|open|padho|पढ़ो|kholo|khol|खोलो|खोल", lower
        ):
            # Only a known note title is a safe follow-up; anything else is a new request.
            title = next(
                (name for name in self._state.notes if name.casefold() == answer.casefold()),
                None,
            )
            if title is not None:
                return resolved("note.read", {"title": title})
            return None
        if re.search(r"note|नोट", lower) and re.search(
            r"write|create|likho|likha|banao|बनाओ", lower
        ):
            # A title supplied by the user completes the pending note creation; the
            # content is preserved from the original request.
            from sunday.core.intent import payload_free

            content = pending.original_text[len(payload_free(pending.original_text)) :].strip()
            if self._unrelated_answer(answer):
                return None  # a new request is not a note title; pending state is cleared
            return resolved("note.create", {"title": answer, "content": content[:500]})
        if re.search(r"file|फ़ाइल|फाइल", lower) and re.search(
            r"read|open|padho|पढ़ो|kholo|khol|खोलो|खोल", lower
        ):
            # Only a path-like answer is a safe follow-up.
            if file_pending or "/" in answer or re.search(r"\.\w{1,5}$", answer):
                return resolved("file.read", {"path": answer})
            return None
        return None

    def _emit(
        self,
        task: TaskRecord,
        kind: str,
        *,
        state: TaskState | None = None,
        message: str = "",
        data: dict[str, Any] | None = None,
    ) -> None:
        if self._cancel.is_set() and kind != "final":
            return  # stale events from a cancelled task are dropped
        event = AgentEvent(
            task_id=task.task_id,
            generation=task.generation,
            kind=kind,  # type: ignore[arg-type]
            state=state,
            message=message[:4000],
            data=data or {},
        )
        try:
            self.events.put_nowait(event)
        except queue.Full:
            pass  # never block the agent on a slow UI

    def _emit_step(self, task: TaskRecord, index: int, record: StepRecord, detail: str) -> None:
        total = len(task.steps)
        permission = record.permission.value if record.permission else "unknown"
        status = record.status.value
        message = (
            f"Step {index}/{total} · {record.tool} · permission {permission} · {status} · {detail}"
        )
        self._emit(
            task,
            "step",
            state=task.state,
            message=message,
            data={
                "index": index,
                "total": total,
                "tool": record.tool,
                "permission": permission,
                "status": status,
            },
        )

    def _emit_step_records(self, task: TaskRecord) -> None:
        for index, record in enumerate(task.steps, start=1):
            if record.permission is not None:
                self._emit_step(task, index, record, record.policy_reason or "planned")

    def _activity_record(
        self,
        task: TaskRecord,
        *,
        capability: str,
        permission: str,
        verification: str,
        status: str,
    ) -> None:
        record = self._activity.record(
            task_id=task.task_id,
            capability=capability,
            permission=permission,
            verification=verification,
            status=status,
        )
        self._emit(task, "activity", data=record.model_dump())

    def _drain_events(self) -> None:
        while True:
            try:
                self.events.get_nowait()
            except queue.Empty:
                return
