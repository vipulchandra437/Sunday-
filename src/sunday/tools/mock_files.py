"""Simulated filesystem tools over an isolated in-memory virtual filesystem."""

from __future__ import annotations

from typing import Any

from pydantic import Field, field_validator

from sunday.core.schemas import PermissionLevel, StrictModel, ToolCategory, ToolSpec
from sunday.tools.base import SimulationState, VirtualFile, normalize_virtual_path


class FilePathArgs(StrictModel):
    path: str = Field(min_length=1, max_length=120)

    @field_validator("path")
    @classmethod
    def _safe_path(cls, value: str) -> str:
        return normalize_virtual_path(value)


class FileCreateArgs(StrictModel):
    path: str = Field(min_length=1, max_length=120)
    content: str = Field(default="", max_length=500)

    @field_validator("path")
    @classmethod
    def _safe_path(cls, value: str) -> str:
        return normalize_virtual_path(value)


class FileRenameArgs(StrictModel):
    path: str = Field(min_length=1, max_length=120)
    new_name: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z0-9._ -]+$")

    @field_validator("path")
    @classmethod
    def _safe_path(cls, value: str) -> str:
        return normalize_virtual_path(value)


class FileMoveArgs(StrictModel):
    path: str = Field(min_length=1, max_length=120)
    destination: str = Field(min_length=1, max_length=100)

    @field_validator("path", "destination")
    @classmethod
    def _safe_path(cls, value: str) -> str:
        return normalize_virtual_path(value)


class FileListArgs(StrictModel):
    directory: str = Field(default="", max_length=100)

    @field_validator("directory")
    @classmethod
    def _safe_path(cls, value: str) -> str:
        return normalize_virtual_path(value) if value.strip() else ""


class FileSearchArgs(StrictModel):
    query: str = Field(min_length=1, max_length=60)


def _missing(path: str) -> ValueError:
    return ValueError(f"Virtual file {path} does not exist.")


def rename_target(path: str, new_name: str) -> str:
    parent = path.rsplit("/", 1)[0] if "/" in path else ""
    return f"{parent}/{new_name}" if parent else new_name


def move_target(path: str, destination: str) -> str:
    name = path.rsplit("/", 1)[-1]
    return f"{destination}/{name}"


def _list(state: SimulationState, args: FileListArgs) -> dict[str, Any]:
    prefix = f"{args.directory}/" if args.directory else ""
    entries = sorted(path for path in state.files if path.startswith(prefix))
    return {"directory": args.directory or ".", "entries": entries}


def _verify_list(
    state: SimulationState, args: FileListArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    prefix = f"{args.directory}/" if args.directory else ""
    expected = sorted(path for path in state.files if path.startswith(prefix))
    ok = observation.get("entries") == expected
    return ok, {"entries": expected}, "listing verified"


def _search(state: SimulationState, args: FileSearchArgs) -> dict[str, Any]:
    needle = args.query.lower()
    matches = sorted(path for path in state.files if needle in path.lower())
    return {"query": args.query, "matches": matches}


def _verify_search(
    state: SimulationState, args: FileSearchArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    needle = args.query.lower()
    expected = sorted(path for path in state.files if needle in path.lower())
    ok = observation.get("matches") == expected
    return ok, {"matches": expected}, "search results verified"


def _read(state: SimulationState, args: FilePathArgs) -> dict[str, Any]:
    entry = state.files.get(args.path)
    if entry is None:
        raise _missing(args.path)
    return {"path": entry.path, "content": entry.content}


def _verify_read(
    state: SimulationState, args: FilePathArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    entry = state.files.get(args.path)
    ok = entry is not None and observation.get("content") == entry.content
    return ok, {"exists": entry is not None}, "file content verified"


def _create(state: SimulationState, args: FileCreateArgs) -> dict[str, Any]:
    overwritten = args.path in state.files
    state.files[args.path] = VirtualFile(args.path, args.content)
    return {"path": args.path, "overwritten": overwritten}


def _verify_create(
    state: SimulationState, args: FileCreateArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    entry = state.files.get(args.path)
    ok = entry is not None and entry.content == args.content
    return ok, {"exists": entry is not None}, "file created with the requested content"


def _rename(state: SimulationState, args: FileRenameArgs) -> dict[str, Any]:
    entry = state.files.get(args.path)
    if entry is None:
        raise _missing(args.path)
    new_path = rename_target(args.path, args.new_name)
    if new_path in state.files:
        raise ValueError(f"Virtual file {new_path} already exists.")
    del state.files[args.path]
    state.files[new_path] = VirtualFile(new_path, entry.content)
    return {"path": new_path, "old_path": args.path}


def _verify_rename(
    state: SimulationState, args: FileRenameArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    new_path = rename_target(args.path, args.new_name)
    ok = args.path not in state.files and new_path in state.files
    return ok, {"renamed": ok}, "rename verified"


def _move(state: SimulationState, args: FileMoveArgs) -> dict[str, Any]:
    entry = state.files.get(args.path)
    if entry is None:
        raise _missing(args.path)
    new_path = move_target(args.path, args.destination)
    if new_path in state.files:
        raise ValueError(f"Virtual file {new_path} already exists.")
    del state.files[args.path]
    state.files[new_path] = VirtualFile(new_path, entry.content)
    return {"path": new_path, "old_path": args.path}


def _verify_move(
    state: SimulationState, args: FileMoveArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    new_path = move_target(args.path, args.destination)
    ok = args.path not in state.files and new_path in state.files
    return ok, {"moved": ok}, "move verified"


def _trash(state: SimulationState, args: FilePathArgs) -> dict[str, Any]:
    entry = state.files.get(args.path)
    if entry is None:
        raise _missing(args.path)
    del state.files[args.path]
    state.trashed[args.path] = entry
    return {"path": args.path, "trashed": True}


def _verify_trash(
    state: SimulationState, args: FilePathArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    ok = args.path not in state.files and args.path in state.trashed
    return ok, {"trashed": ok}, "file moved to the simulated trash"


def _create_risk(args: dict[str, Any], state: SimulationState) -> PermissionLevel:
    return PermissionLevel.CONFIRM if args.get("path") in state.files else PermissionLevel.ALLOW


def build_specs() -> list[ToolSpec]:
    return [
        ToolSpec(
            tool_id="file.list",
            name="List files",
            description="List virtual files in a directory.",
            category=ToolCategory.FILESYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=FileListArgs,
            execute=_list,
            verify=_verify_list,
            verification="The listing matches the virtual filesystem.",
            output_fields=("entries",),
        ),
        ToolSpec(
            tool_id="file.search",
            name="Search files",
            description="Search virtual file paths.",
            category=ToolCategory.FILESYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=FileSearchArgs,
            execute=_search,
            verify=_verify_search,
            verification="The matches match the virtual filesystem.",
            output_fields=("matches",),
        ),
        ToolSpec(
            tool_id="file.read",
            name="Read file",
            description="Read a virtual file.",
            category=ToolCategory.FILESYSTEM,
            risk=PermissionLevel.ALLOW,
            args_model=FilePathArgs,
            execute=_read,
            verify=_verify_read,
            preconditions=("The virtual file exists.",),
            verification="The returned content matches the virtual file.",
            output_fields=("path", "content"),
        ),
        ToolSpec(
            tool_id="file.create",
            name="Create file",
            description="Create a virtual file. Overwriting an existing file needs confirmation.",
            category=ToolCategory.FILESYSTEM,
            risk=PermissionLevel.ALLOW,
            risk_rule=_create_risk,
            args_model=FileCreateArgs,
            execute=_create,
            verify=_verify_create,
            verification="The virtual file exists with the requested content.",
            output_fields=("path", "overwritten"),
        ),
        ToolSpec(
            tool_id="file.rename",
            name="Rename file",
            description="Rename a virtual file. Consequential: requires confirmation.",
            category=ToolCategory.FILESYSTEM,
            risk=PermissionLevel.CONFIRM,
            args_model=FileRenameArgs,
            execute=_rename,
            verify=_verify_rename,
            preconditions=("The virtual file exists and the target name is free.",),
            verification="The old path is gone and the new path exists.",
            output_fields=("path", "old_path"),
        ),
        ToolSpec(
            tool_id="file.move",
            name="Move file",
            description="Move a virtual file to another directory. Requires confirmation.",
            category=ToolCategory.FILESYSTEM,
            risk=PermissionLevel.CONFIRM,
            args_model=FileMoveArgs,
            execute=_move,
            verify=_verify_move,
            preconditions=("The virtual file exists and the target path is free.",),
            verification="The old path is gone and the destination path exists.",
            output_fields=("path", "old_path"),
        ),
        ToolSpec(
            tool_id="file.trash",
            name="Delete file",
            description=(
                "Delete a virtual file by moving it to the simulated trash. Requires confirmation. "
                "path is only the path token from the request, including directories, never "
                "prefixed with 'file/'; if a delete/remove request names no path, use the named "
                "item as path."
            ),
            category=ToolCategory.FILESYSTEM,
            risk=PermissionLevel.CONFIRM,
            args_model=FilePathArgs,
            execute=_trash,
            verify=_verify_trash,
            preconditions=("The virtual file exists.",),
            verification="The file is gone from the virtual filesystem and in the trash.",
            output_fields=("path", "trashed"),
        ),
    ]
