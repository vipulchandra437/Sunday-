"""Phase 2.1 M10 offline performance probe (mock/scripted provider, no model calls).

Measures deterministic intent latency, simulated execution latency, UI feedback latency,
idle app working set and model-call counts per route. Writes a JSON evidence file.

    .\\.venv\\Scripts\\python.exe scripts\\phase2_1_performance_probe.py
    .\\.venv\\Scripts\\python.exe scripts\\phase2_1_performance_probe.py ^
        --out docs\\phase2_1_performance.json
"""

from __future__ import annotations

import argparse
import json
import queue
import statistics
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psutil

from sunday.brain.providers.base import (
    CancelToken,
    ChatProvider,
    ChatRequest,
    LocalModel,
    ProviderState,
    ProviderStatus,
)
from sunday.brain.providers.mock import MockProvider
from sunday.brain.session import ChatSession
from sunday.core.config import Settings
from sunday.core.errors import ProviderError
from sunday.core.intent import analyze
from sunday.core.registry import build_default_registry
from sunday.core.schemas import TaskState
from sunday.core.task_manager import AgentTaskManager


class ScriptedProvider(ChatProvider):
    """Minimal queued-reply provider used to count calls (TEST ONLY)."""

    name = "scripted"
    model = "scripted"
    display_name = "Scripted (TEST ONLY)"
    is_mock = True

    def __init__(self, replies: list[str]) -> None:
        self.replies = list(replies)
        self.calls = 0

    def list_local_models(self) -> list[LocalModel]:
        return [LocalModel(id="scripted", digest="scripted", loaded=True)]

    def check_status(self) -> ProviderStatus:
        return ProviderStatus(state=ProviderState.READY, detail="Scripted provider (TEST ONLY).")

    def stream_chat(self, request: ChatRequest, cancel: CancelToken) -> Iterator[str]:
        self.calls += 1
        if cancel.is_cancelled():
            raise ProviderError("cancelled")
        if not self.replies:
            raise ProviderError("no scripted reply")
        yield self.replies.pop(0)

    def close(self) -> None:
        return None


def _summary(values: list[float]) -> dict[str, Any]:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round(0.95 * (len(ordered) - 1)))))
    return {
        "samples": len(ordered),
        "min": round(ordered[0], 3),
        "median": round(statistics.median(ordered), 3),
        "p95": round(ordered[index], 3),
        "max": round(ordered[-1], 3),
    }


def _run_task(
    manager: AgentTaskManager, provider: ScriptedProvider, text: str, timeout: float = 5.0
) -> tuple[TaskState, int]:
    task = manager.submit(text)
    final_state = task.state
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            event = manager.events.get(timeout=0.05)
        except queue.Empty:
            if not manager.is_busy:
                break
            continue
        if event.kind == "final":
            final_state = event.state or task.state
            break
    return final_state, provider.calls


def measure_calls() -> dict[str, Any]:
    settings = Settings(provider="mock")
    plan = json.dumps(
        {
            "schema_version": 1,
            "kind": "action",
            "steps": [
                {"tool": "app.open", "args": {"app_id": "notepad"}},
                {"tool": "app.focus", "args": {"app_id": "notepad"}},
            ],
        }
    )
    results: dict[str, Any] = {}
    cases = {
        "deterministic_action": ("Open Calculator", [], 0),
        "chat": ("Hello Sunday", ["Hello!"], 1),
        "planner_action": ("Open Notepad and then focus Notepad.", [plan], 1),
        "planner_one_repair": (
            "Open Notepad and then focus Notepad.",
            ["not json", plan],
            2,
        ),
    }
    for name, (text, replies, expected) in cases.items():
        provider = ScriptedProvider(replies)
        manager = AgentTaskManager(settings, provider)
        try:
            state, calls = _run_task(manager, provider, text)
        finally:
            manager.close()
        results[name] = {
            "state": state.value,
            "model_calls": calls,
            "expected_calls": expected,
            "within_target": calls == expected and state is TaskState.COMPLETED,
        }
    return results


def measure_intent() -> dict[str, Any]:
    samples = [
        "Open Calculator",
        "Check my battery.",
        "Set volume to 40 percent.",
        "Calculator kholo",
        "नोटपैड खोलो।",
        "Brave browser open kar do.",
    ]
    for text in samples:
        analyze(text)
    timings: list[float] = []
    for _ in range(50):
        for text in samples:
            started = time.perf_counter()
            analyze(text)
            timings.append((time.perf_counter() - started) * 1000)
    result = _summary(timings)
    result["target_ms"] = 100.0
    result["within_target"] = result["max"] < 100.0
    return result


def measure_simulated_execution() -> dict[str, Any]:
    settings = Settings(provider="mock")
    timings: list[float] = []
    for _ in range(5):
        provider = ScriptedProvider([])
        manager = AgentTaskManager(settings, provider)
        try:
            started = time.perf_counter()
            state, calls = _run_task(manager, provider, "Open Calculator")
            elapsed = (time.perf_counter() - started) * 1000
            assert state is TaskState.COMPLETED and calls == 0
        finally:
            manager.close()
        timings.append(elapsed)
    result = _summary(timings)
    result["target_ms"] = 500.0
    result["within_target"] = result["median"] < 500.0
    return result


def ui_child() -> int:
    import tkinter

    from customtkinter.windows.widgets.appearance_mode.appearance_mode_tracker import (
        AppearanceModeTracker,
    )
    from customtkinter.windows.widgets.scaling.scaling_tracker import ScalingTracker

    from sunday.ui.app import SundayApp

    def reset() -> None:
        ScalingTracker.window_widgets_dict.clear()
        ScalingTracker.window_dpi_scaling_dict.clear()
        ScalingTracker.update_loop_running = False
        AppearanceModeTracker.app_list.clear()
        AppearanceModeTracker.callback_list.clear()
        AppearanceModeTracker.update_loop_running = False
        if tkinter._default_root is not None:
            tkinter._default_root = None

    settings = Settings(provider="mock")
    provider = MockProvider(delay_seconds=2.0)
    app = SundayApp(settings, session=ChatSession(provider, settings), start_health_check=False)
    app.withdraw()
    app.update()
    time.sleep(0.3)
    app.update()
    proc = psutil.Process()
    memory = proc.memory_info()
    idle = {
        "working_set_mb": round(memory.rss / (1024 * 1024), 1),
        "private_mb": round(getattr(memory, "private", 0) / (1024 * 1024), 1),
        "free_ram_gb": round(psutil.virtual_memory().available / (1024**3), 2),
    }
    app.close()
    reset()

    samples: list[float] = []
    for index in range(8):
        provider = MockProvider(delay_seconds=2.0)
        app = SundayApp(settings, session=ChatSession(provider, settings), start_health_check=False)
        app.withdraw()
        app.update()
        app.composer.insert("1.0", f"Hi SUNDAY {index}")
        started = time.perf_counter()
        app._on_send()  # noqa: SLF001 - measuring UI feedback path
        app.update_idletasks()
        elapsed = (time.perf_counter() - started) * 1000
        assert "Generating" in app.status_label.cget("text")
        assert "Hi SUNDAY" in app.transcript_text()
        samples.append(elapsed)
        app.close()
        reset()
    print(json.dumps({"idle": idle, "feedback_ms": samples}))
    return 0


def measure_ui() -> dict[str, Any]:
    completed = subprocess.run(  # noqa: S603 - fixed own script path, no user input
        [sys.executable, __file__, "--ui-child"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        check=True,
    )
    lines = [line for line in completed.stdout.splitlines() if line.strip().startswith("{")]
    data = json.loads(lines[-1])
    feedback = _summary(data["feedback_ms"])
    feedback["target_ms"] = 100.0
    feedback["within_target"] = feedback["median"] < 100.0
    idle = data["idle"]
    idle["target_mb"] = 250.0
    idle["within_target"] = idle["working_set_mb"] < 250.0
    return {"idle_app": idle, "feedback": feedback}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 2.1 offline performance probe")
    parser.add_argument("--ui-child", action="store_true")
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.ui_child:
        return ui_child()

    build_default_registry()
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "environment": (
            "Windows 11, Python 3.12.10 .venv, offline mock/scripted provider (no model calls)"
        ),
        "intent": measure_intent(),
        "simulated_execution": measure_simulated_execution(),
        "model_calls": measure_calls(),
        "ui": measure_ui(),
        "note": (
            "Engineering measurements only; UI feedback uses a withdrawn window and MockProvider."
        ),
    }
    text = json.dumps(report, ensure_ascii=False, indent=2)
    print(text)
    if args.out is not None:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"Saved {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
