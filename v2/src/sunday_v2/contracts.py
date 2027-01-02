"""Typed public contracts. The client cannot supply a tool plan."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class PreviewRequest(Strict):
    command: str = Field(min_length=1, max_length=160)


class Plan(Strict):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)
    action: Literal["window.list", "app.focus"]
    target: Literal["Calculator", "Notepad"] | None = None

    @model_validator(mode="after")
    def valid_target(self) -> "Plan":
        if (self.action == "app.focus") != (self.target is not None):
            raise ValueError("Action and target do not match.")
        return self


class EmptyRequest(Strict):
    """Simulate/cancel endpoints accept no client-selected action fields."""


class TaskView(Strict):
    task_id: str
    simulation_only: Literal[True] = True
    state: Literal["preview", "running", "completed", "cancelled", "expired", "failed"]
    plan: Plan
    expires_in_seconds: int
    verified: bool = False
    result: dict[str, object] | None = None
