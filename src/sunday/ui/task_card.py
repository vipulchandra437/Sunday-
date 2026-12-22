"""Structured task-card text rendered into the transcript (no raw JSON by default)."""

from __future__ import annotations

from sunday.core.schemas import PermissionLevel, StepRecord, TaskRecord

PERMISSION_LABELS: dict[PermissionLevel, str] = {
    PermissionLevel.ALLOW: "Allowed",
    PermissionLevel.CONFIRM: "Needs approval",
    PermissionLevel.BLOCK: "Blocked",
}

SIMULATION_NOTICE = "Simulation only. No real system changes were made."


def task_header(task: TaskRecord) -> str:
    return (
        f"\nSUNDAY Task · {task.task_id}\n"
        f"Requested: {task.request_text}\n"
        "Agent Preview · SIMULATION ONLY · No real applications, files or settings are touched.\n"
    )


def step_line(index: int, total: int, step: StepRecord) -> str:
    permission = PERMISSION_LABELS.get(step.permission, "-") if step.permission else "-"
    status = step.status.value.replace("_", " ")
    verified = ""
    if step.verification is not None:
        verified = " · verified" if step.verification.verified else " · NOT verified"
    return f"  Step {index}/{total} · {step.tool} · Permission: {permission} · {status}{verified}\n"


def task_footer(task: TaskRecord) -> str:
    if task.error:
        return f"Result: {task.final_message}\nReason: {task.error}\n"
    return f"Result: {task.final_message or task.state.value}\n"
