"""Lightweight available-RAM guard with hysteresis.

Used before starting heavy local inference (planner calls, live evaluation
cases). It never unloads models, changes global settings or terminates other
applications: it only decides whether SUNDAY may start new heavy work.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

import psutil

GiB = 1024**3
NORMAL_MIN_BYTES = 3 * GiB
CAUTION_MIN_BYTES = int(1.5 * GiB)
# Extra headroom needed to leave the CRITICAL level, to stop rapid oscillation.
RECOVERY_MARGIN_BYTES = 256 * 1024**2


class ResourceLevel(StrEnum):
    NORMAL = "normal"
    CAUTION = "caution"
    CRITICAL = "critical"


@dataclass(frozen=True)
class ResourceState:
    level: ResourceLevel
    available_bytes: int | None
    available_gb: float | None
    detail: str
    monitoring_ok: bool = True


def _default_available() -> int:
    return int(psutil.virtual_memory().available)


def _detail_for(level: ResourceLevel, available_gb: float) -> str:
    if level is ResourceLevel.CRITICAL:
        return (
            f"Critical: only {available_gb:.2f} GB RAM available. New AI inference is paused "
            "until memory recovers; close other applications or cancel the task."
        )
    if level is ResourceLevel.CAUTION:
        return (
            f"Low memory: {available_gb:.2f} GB available. SUNDAY will run one request at a "
            "time and may pause if it drops further."
        )
    return f"{available_gb:.2f} GB available."


class ResourceGuard:
    """Samples available RAM and decides whether heavy inference may start."""

    def __init__(
        self,
        available_reader: Callable[[], int] | None = None,
        *,
        normal_min_bytes: int = NORMAL_MIN_BYTES,
        caution_min_bytes: int = CAUTION_MIN_BYTES,
    ) -> None:
        self._read = available_reader or _default_available
        self._normal_min = normal_min_bytes
        self._caution_min = caution_min_bytes
        self._last_level = ResourceLevel.NORMAL
        self._last_state: ResourceState | None = None

    def sample(self) -> ResourceState:
        try:
            available = int(self._read())
            if available < 0:
                raise ValueError("negative available memory")
        except Exception:  # monitoring failure must never look like healthy memory
            last = self._last_state
            level = last.level if last is not None else ResourceLevel.CAUTION
            return ResourceState(
                level=level,
                available_bytes=None,
                available_gb=None,
                detail=(
                    "Memory status is unavailable right now. "
                    + (
                        "Keeping the last known level."
                        if last is not None
                        else "Being cautious until it can be read."
                    )
                ),
                monitoring_ok=False,
            )
        if available < self._caution_min:
            level = ResourceLevel.CRITICAL
        elif self._last_level is ResourceLevel.CRITICAL and available < (
            self._caution_min + RECOVERY_MARGIN_BYTES
        ):
            level = ResourceLevel.CRITICAL
        elif available < self._normal_min:
            level = ResourceLevel.CAUTION
        else:
            level = ResourceLevel.NORMAL
        self._last_level = level
        state = ResourceState(
            level=level,
            available_bytes=available,
            available_gb=round(available / GiB, 2),
            detail=_detail_for(level, available / GiB),
        )
        self._last_state = state
        return state

    def can_start_heavy_inference(self) -> bool:
        return self.sample().level is not ResourceLevel.CRITICAL
