"""Simulated application tools. No real process is started or closed."""

from __future__ import annotations

from typing import Any, Literal

from sunday.core.schemas import PermissionLevel, StrictModel, ToolCategory, ToolSpec
from sunday.tools.base import AppInfo, SimulationState

APP_TITLES = {"calculator": "Calculator", "notepad": "Notepad", "brave": "Brave"}


class AppTargetArgs(StrictModel):
    app_id: Literal["calculator", "notepad", "brave"]


def _open(state: SimulationState, args: AppTargetArgs) -> dict[str, Any]:
    already = args.app_id in state.running_apps
    if not already:
        state.running_apps[args.app_id] = AppInfo(args.app_id, APP_TITLES[args.app_id])
    state.active_app = args.app_id
    return {"app_id": args.app_id, "already_running": already, "active": True}


def _verify_open(
    state: SimulationState, args: AppTargetArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation  # Mutations are verified from state only, never from the executor's report.
    running = args.app_id in state.running_apps
    active = state.active_app == args.app_id
    return (
        running and active,
        {"running": running, "active": active},
        f"{args.app_id} is running and active" if running and active else "app not opened",
    )


def _focus(state: SimulationState, args: AppTargetArgs) -> dict[str, Any]:
    if args.app_id not in state.running_apps:
        raise ValueError(f"{args.app_id} is not running in the simulation.")
    state.active_app = args.app_id
    return {"app_id": args.app_id, "active": True}


def _verify_focus(
    state: SimulationState, args: AppTargetArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    active = state.active_app == args.app_id
    return active, {"active": active}, "app focused" if active else "app not focused"


def _close(state: SimulationState, args: AppTargetArgs) -> dict[str, Any]:
    if args.app_id not in state.running_apps:
        raise ValueError(f"{args.app_id} is not running in the simulation.")
    del state.running_apps[args.app_id]
    if state.active_app == args.app_id:
        state.active_app = next(iter(state.running_apps), None)
    return {"app_id": args.app_id, "closed": True}


def _verify_close(
    state: SimulationState, args: AppTargetArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    closed = args.app_id not in state.running_apps
    return closed, {"closed": closed}, "app closed" if closed else "app still running"


def build_specs() -> list[ToolSpec]:
    return [
        ToolSpec(
            tool_id="app.open",
            name="Open application",
            description=(
                "Open an approved application in the simulation (calculator, notepad, brave). "
                "Use to launch the app itself, not to open a web URL."
            ),
            category=ToolCategory.APPLICATIONS,
            risk=PermissionLevel.ALLOW,
            args_model=AppTargetArgs,
            execute=_open,
            verify=_verify_open,
            verification="The app is running and active in the simulated environment.",
            output_fields=("app_id", "active"),
        ),
        ToolSpec(
            tool_id="app.focus",
            name="Focus application",
            description="Bring a running application to the front. It must already be running.",
            category=ToolCategory.APPLICATIONS,
            risk=PermissionLevel.ALLOW,
            args_model=AppTargetArgs,
            execute=_focus,
            verify=_verify_focus,
            preconditions=("The application is running.",),
            verification="The app is the active app in the simulated environment.",
            output_fields=("app_id", "active"),
        ),
        ToolSpec(
            tool_id="app.close",
            name="Close application",
            description="Close a running application. May discard unsaved work.",
            category=ToolCategory.APPLICATIONS,
            risk=PermissionLevel.CONFIRM,
            args_model=AppTargetArgs,
            execute=_close,
            verify=_verify_close,
            preconditions=("The application is running.",),
            verification="The app is no longer running in the simulated environment.",
            output_fields=("app_id", "closed"),
        ),
    ]
