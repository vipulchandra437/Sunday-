"""Simulated system tools. Real battery, memory, volume or power are never touched."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from sunday.core.schemas import PermissionLevel, StrictModel, ToolCategory, ToolSpec
from sunday.tools.base import SimulationState


class NoArgs(StrictModel):
    pass


class ValueArgs(StrictModel):
    value: int = Field(ge=0, le=100)


def _status(state: SimulationState, args: NoArgs) -> dict[str, Any]:
    del args
    return {
        "battery_percent": state.battery_percent,
        "ram_used_percent": state.ram_used_percent,
        "volume": state.volume,
        "brightness": state.brightness,
        "running_apps": sorted(state.running_apps),
    }


def _verify_status(
    state: SimulationState, args: NoArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del args
    expected = {
        "battery_percent": state.battery_percent,
        "ram_used_percent": state.ram_used_percent,
        "volume": state.volume,
        "brightness": state.brightness,
    }
    observed = {key: observation.get(key) for key in expected}
    return observed == expected, observed, "status matches the simulated environment"


def _battery(state: SimulationState, args: NoArgs) -> dict[str, Any]:
    del args
    return {"battery_percent": state.battery_percent, "power_request": state.power_request}


def _verify_battery(
    state: SimulationState, args: NoArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del args
    ok = observation.get("battery_percent") == state.battery_percent
    return ok, {"battery_percent": state.battery_percent}, "battery reading verified"


def _memory(state: SimulationState, args: NoArgs) -> dict[str, Any]:
    del args
    return {"ram_used_percent": state.ram_used_percent}


def _verify_memory(
    state: SimulationState, args: NoArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del args
    ok = observation.get("ram_used_percent") == state.ram_used_percent
    return ok, {"ram_used_percent": state.ram_used_percent}, "memory reading verified"


def _set_volume(state: SimulationState, args: ValueArgs) -> dict[str, Any]:
    state.volume = args.value
    return {"volume": state.volume}


def _verify_volume(
    state: SimulationState, args: ValueArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    ok = state.volume == args.value
    return ok, {"volume": state.volume, "expected": args.value}, "volume matches the request"


def _set_brightness(state: SimulationState, args: ValueArgs) -> dict[str, Any]:
    state.brightness = args.value
    return {"brightness": state.brightness}


def _verify_brightness(
    state: SimulationState, args: ValueArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    ok = state.brightness == args.value
    return ok, {"brightness": state.brightness, "expected": args.value}, "brightness matches"


def _lock(state: SimulationState, args: NoArgs) -> dict[str, Any]:
    del args
    state.locked = True
    return {"locked": True}


def _verify_lock(
    state: SimulationState, args: NoArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del args, observation
    return state.locked, {"locked": state.locked}, "lock request recorded in simulation"


def _power(kind: str):
    def execute(state: SimulationState, args: NoArgs) -> dict[str, Any]:
        del args
        state.power_request = kind
        return {"power_request": kind}

    def verify(
        state: SimulationState, args: NoArgs, observation: dict[str, Any]
    ) -> tuple[bool, dict[str, Any], str]:
        del args, observation
        ok = state.power_request == kind
        return ok, {"power_request": state.power_request}, f"{kind} request recorded in simulation"

    return execute, verify


_shutdown_execute, _shutdown_verify = _power("shutdown")
_restart_execute, _restart_verify = _power("restart")


def build_specs() -> list[ToolSpec]:
    return [
        ToolSpec(
            tool_id="system.status",
            name="System status",
            description="Read simulated system status (battery, memory, volume, brightness).",
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=NoArgs,
            execute=_status,
            verify=_verify_status,
            verification="The reported status matches the simulated environment.",
            output_fields=("battery_percent", "ram_used_percent", "volume", "brightness"),
        ),
        ToolSpec(
            tool_id="system.battery",
            name="Battery level",
            description="Read the simulated battery percentage.",
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=NoArgs,
            execute=_battery,
            verify=_verify_battery,
            verification="The reading matches the simulated battery state.",
            output_fields=("battery_percent",),
        ),
        ToolSpec(
            tool_id="system.memory",
            name="Memory usage",
            description="Read the simulated RAM usage percentage.",
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=NoArgs,
            execute=_memory,
            verify=_verify_memory,
            verification="The reading matches the simulated memory state.",
            output_fields=("ram_used_percent",),
        ),
        ToolSpec(
            tool_id="system.volume",
            name="Set volume",
            description="Set the simulated system volume (0-100).",
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=ValueArgs,
            execute=_set_volume,
            verify=_verify_volume,
            verification="The simulated volume equals the requested value.",
            output_fields=("volume",),
        ),
        ToolSpec(
            tool_id="system.brightness",
            name="Set brightness",
            description="Set the simulated screen brightness (0-100).",
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=ValueArgs,
            execute=_set_brightness,
            verify=_verify_brightness,
            verification="The simulated brightness equals the requested value.",
            output_fields=("brightness",),
        ),
        ToolSpec(
            tool_id="system.lock",
            name="Lock screen",
            description="Lock the workstation. Consequential: requires confirmation.",
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.CONFIRM,
            args_model=NoArgs,
            execute=_lock,
            verify=_verify_lock,
            verification="The simulated lock state is set.",
            output_fields=("locked",),
        ),
        ToolSpec(
            tool_id="system.shutdown",
            name="Shut down",
            description=(
                "Shut down the computer. Consequential: requires confirmation. Use only for "
                "shutdown/power-off requests, not restart."
            ),
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.CONFIRM,
            args_model=NoArgs,
            execute=_shutdown_execute,
            verify=_shutdown_verify,
            verification="The simulated power request is recorded.",
            output_fields=("power_request",),
        ),
        ToolSpec(
            tool_id="system.restart",
            name="Restart",
            description=(
                "Restart the computer. Consequential: requires confirmation. Use for "
                "restart/reboot requests."
            ),
            category=ToolCategory.SYSTEM,
            risk=PermissionLevel.CONFIRM,
            args_model=NoArgs,
            execute=_restart_execute,
            verify=_restart_verify,
            verification="The simulated power request is recorded.",
            output_fields=("power_request",),
        ),
    ]
