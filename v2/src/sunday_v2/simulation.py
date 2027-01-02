"""Deterministic simulation only. No OS or browser access."""
from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from threading import Lock
from time import monotonic
from uuid import uuid4

from sunday_v2.contracts import Plan, TaskView


class UnsupportedCommand(ValueError):
    pass


class UnknownTask(LookupError):
    pass


class InvalidState(ValueError):
    pass


class CapacityExceeded(RuntimeError):
    pass


# Exact allowlisted phrases, not substring matches or untrusted model plans.
_LIST = ("list open apps", "show open windows", "खुले ऐप दिखाओ", "open apps dikhao")
_FOCUS = {
    "focus calculator": "Calculator", "calculator par focus karo": "Calculator",
    "कैलकुलेटर पर फोकस करो": "Calculator", "focus notepad": "Notepad",
    "notepad par focus karo": "Notepad", "नोटपैड पर फोकस करो": "Notepad",
}


def plan_command(command: str) -> Plan:
    """Only whole-phrase exact matches after whitespace/case normalization."""
    normalized = " ".join(command.casefold().split())
    if normalized in _LIST:
        return Plan(action="window.list")
    if normalized in _FOCUS:
        return Plan(action="app.focus", target=_FOCUS[normalized])
    raise UnsupportedCommand("Unsupported command; no task created.")


@dataclass
class _Task:
    plan: Plan
    expires: float
    state: str = "preview"
    verified: bool = False
    result: dict[str, object] | None = None


class _Fixture:
    """An imaginary desktop that is never connected to a device."""

    def __init__(self) -> None:
        self.apps = ("Calculator", "Notepad")
        self.focus: str | None = None

    def dispatch(self, plan: Plan) -> dict[str, object]:
        if plan.action == "window.list" and plan.target is None:
            return {"apps": list(self.apps)}
        if plan.action == "app.focus" and plan.target in self.apps:
            self.focus = plan.target
            return {"focused": self.focus}
        raise UnsupportedCommand("Unsupported simulation plan.")

    def verify(self, plan: Plan, result: dict[str, object]) -> bool:
        # Re-read fixture state rather than accepting the executor's status claim.
        if plan.action == "window.list":
            return result == {"apps": list(self.apps)}
        return plan.target in self.apps and self.focus == plan.target and result == {
            "focused": plan.target
        }


class SimulationService:
    """Single-process, bounded prototype; not durable or deployable as-is."""

    def __init__(self, *, ttl: int = 120, capacity: int = 128,
                 clock: Callable[[], float] = monotonic) -> None:
        if ttl <= 0 or capacity <= 0:
            raise ValueError("Invalid service limits.")
        self._ttl, self._capacity, self._clock = ttl, capacity, clock
        self._tasks: dict[str, _Task] = {}
        self._lock = Lock()
        self._fixture = _Fixture()

    def _expire(self, task: _Task) -> None:
        if task.state == "preview" and self._clock() >= task.expires:
            task.state = "expired"

    def _view(self, task_id: str, task: _Task) -> TaskView:
        self._expire(task)
        return TaskView(
            task_id=task_id, state=task.state, plan=task.plan,
            expires_in_seconds=max(0, int(task.expires - self._clock())),
            verified=task.verified, result=deepcopy(task.result),
        )

    def _get(self, task_id: str) -> _Task:
        try:
            return self._tasks[task_id]
        except KeyError:
            raise UnknownTask("Unknown task.") from None

    def preview(self, command: str) -> TaskView:
        plan = plan_command(command)
        with self._lock:
            if len(self._tasks) >= self._capacity:
                # Never evict a still-authorizable task or silently recycle its ID.
                raise CapacityExceeded("Simulation storage is full; restart the dev service.")
            task_id = uuid4().hex
            task = _Task(plan, self._clock() + self._ttl)
            self._tasks[task_id] = task
            return self._view(task_id, task)

    def status(self, task_id: str) -> TaskView:
        with self._lock:
            return self._view(task_id, self._get(task_id))

    def list_tasks(self) -> list[TaskView]:
        with self._lock:
            return [self._view(task_id, task) for task_id, task in reversed(self._tasks.items())]

    def execute(self, task_id: str) -> TaskView:
        with self._lock:
            task = self._get(task_id)
            self._expire(task)
            if task.state == "completed":
                return self._view(task_id, task)  # repeat reads receipt, not re-dispatch
            if task.state != "preview":
                raise InvalidState("Task is not executable.")
            task.state = "running"
            try:
                result = self._fixture.dispatch(task.plan)
                if self._fixture.verify(task.plan, result):
                    task.verified = True
                    task.result = result
                    task.state = "completed"
                else:
                    task.state = "failed"
            except Exception:
                task.state = "failed"
                task.verified = False
                task.result = None
            return self._view(task_id, task)

    def cancel(self, task_id: str) -> TaskView:
        with self._lock:
            task = self._get(task_id)
            self._expire(task)
            if task.state == "cancelled":
                return self._view(task_id, task)
            if task.state != "preview":
                raise InvalidState("Task is no longer cancellable.")
            task.state = "cancelled"
            return self._view(task_id, task)
