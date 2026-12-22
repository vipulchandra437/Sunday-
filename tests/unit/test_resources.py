"""Resource guard: normal/caution/critical levels, hysteresis and failure handling."""

from __future__ import annotations

from sunday.core.resources import (
    CAUTION_MIN_BYTES,
    NORMAL_MIN_BYTES,
    RECOVERY_MARGIN_BYTES,
    ResourceGuard,
    ResourceLevel,
)

GiB = 1024**3


def guard(value: int | list[int]) -> ResourceGuard:
    values = list(value) if isinstance(value, list) else [value]
    return ResourceGuard(lambda: values.pop(0) if len(values) > 1 else values[0])


def test_normal_level() -> None:
    state = guard(8 * GiB).sample()
    assert state.level is ResourceLevel.NORMAL
    assert state.available_gb == 8.0
    assert state.monitoring_ok is True
    assert guard(8 * GiB).can_start_heavy_inference() is True


def test_caution_level() -> None:
    for value in (NORMAL_MIN_BYTES - 1, 2 * GiB, CAUTION_MIN_BYTES + 1):
        state = guard(value).sample()
        assert state.level is ResourceLevel.CAUTION, value
    assert guard(2 * GiB).can_start_heavy_inference() is True


def test_critical_level_blocks_new_inference() -> None:
    for value in (CAUTION_MIN_BYTES - 1, GiB, 200 * 1024**2):
        state = guard(value).sample()
        assert state.level is ResourceLevel.CRITICAL, value
        assert "Critical" in state.detail
    assert guard(1 * GiB).can_start_heavy_inference() is False


def test_recovery_requires_hysteresis() -> None:
    g = guard(
        [
            1 * GiB,
            CAUTION_MIN_BYTES + RECOVERY_MARGIN_BYTES - 1,
            CAUTION_MIN_BYTES + RECOVERY_MARGIN_BYTES + 1,
        ]
    )
    assert g.sample().level is ResourceLevel.CRITICAL
    # just above the critical threshold but inside the recovery margin: stays critical
    assert g.sample().level is ResourceLevel.CRITICAL
    # past the margin: recovers to caution
    assert g.sample().level is ResourceLevel.CAUTION


def test_no_oscillation_at_the_boundary() -> None:
    g = guard(
        [
            CAUTION_MIN_BYTES - 1,
            CAUTION_MIN_BYTES + 10,
            CAUTION_MIN_BYTES - 1,
            CAUTION_MIN_BYTES + 10,
        ]
    )
    levels = [g.sample().level for _ in range(4)]
    assert levels == [
        ResourceLevel.CRITICAL,
        ResourceLevel.CRITICAL,
        ResourceLevel.CRITICAL,
        ResourceLevel.CRITICAL,
    ]


def test_monitoring_failure_is_not_healthy_memory() -> None:
    def broken() -> int:
        raise RuntimeError("psutil failed")

    state = ResourceGuard(broken).sample()
    assert state.monitoring_ok is False
    assert state.level is ResourceLevel.CAUTION
    assert state.available_bytes is None


def test_monitoring_failure_keeps_last_known_level() -> None:
    values: list[int | Exception] = [1 * GiB, RuntimeError("boom")]

    def reader() -> int:
        value = values.pop(0)
        if isinstance(value, Exception):
            raise value
        return value

    g = ResourceGuard(reader)
    assert g.sample().level is ResourceLevel.CRITICAL
    failed = g.sample()
    assert failed.monitoring_ok is False
    assert failed.level is ResourceLevel.CRITICAL
    assert g.can_start_heavy_inference() is False


def test_task_manager_does_not_start_planning_when_memory_is_critical() -> None:
    from helpers import ScriptedProvider, final_event, run_task
    from sunday.core.config import Settings
    from sunday.core.schemas import TaskState
    from sunday.core.task_manager import AgentTaskManager

    provider = ScriptedProvider([])
    manager = AgentTaskManager(
        Settings(provider="mock"),
        provider,
        resource_guard=ResourceGuard(lambda: 200 * 1024**2),
    )
    try:
        manager.submit("Read the note ideas.")
        events = run_task(manager)
    finally:
        manager.close()
    final = final_event(events)
    assert final.state is TaskState.FAILED
    assert "Critical" in final.message
    assert provider.requests == []


def test_task_manager_plans_normally_when_memory_is_healthy() -> None:
    import json

    from helpers import ScriptedProvider, final_event, run_task
    from sunday.core.config import Settings
    from sunday.core.schemas import TaskState
    from sunday.core.task_manager import AgentTaskManager

    reply = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "message": "",
            "steps": [{"tool": "note.read", "args": {"title": "ideas"}}],
        }
    )
    provider = ScriptedProvider([reply])
    manager = AgentTaskManager(
        Settings(provider="mock"),
        provider,
        resource_guard=ResourceGuard(lambda: 8 * GiB),
    )
    try:
        manager.submit("Read the note ideas.")
        events = run_task(manager)
    finally:
        manager.close()
    assert final_event(events).state is TaskState.COMPLETED
    assert len(provider.requests) == 1
