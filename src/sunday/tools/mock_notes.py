"""Simulated notes tools over isolated in-memory state."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from sunday.core.schemas import PermissionLevel, StrictModel, ToolCategory, ToolSpec
from sunday.tools.base import Note, SimulationState

NOTE_TITLE = r"^[A-Za-z0-9._ -]+$"


class NoteCreateArgs(StrictModel):
    title: str = Field(min_length=1, max_length=40, pattern=NOTE_TITLE)
    content: str = Field(default="", max_length=500)


class NoteReadArgs(StrictModel):
    title: str = Field(min_length=1, max_length=40, pattern=NOTE_TITLE)


class NoteListArgs(StrictModel):
    pass


def _create(state: SimulationState, args: NoteCreateArgs) -> dict[str, Any]:
    overwritten = args.title in state.notes
    state.notes[args.title] = Note(args.title, args.content)
    return {"title": args.title, "overwritten": overwritten}


def _verify_create(
    state: SimulationState, args: NoteCreateArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del observation
    note = state.notes.get(args.title)
    ok = note is not None and note.content == args.content
    return ok, {"exists": note is not None}, "note created with the requested content"


def resolve_note_title(state: SimulationState, title: str) -> str:
    """Exact match first, then a unique case-insensitive match; never invents a note."""
    if title in state.notes:
        return title
    matches = [name for name in state.notes if name.casefold() == title.casefold()]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise ValueError(f"Note title {title!r} is ambiguous: {', '.join(sorted(matches))}.")
    raise ValueError(f"Note {title!r} does not exist.")


def _read(state: SimulationState, args: NoteReadArgs) -> dict[str, Any]:
    note = state.notes.get(resolve_note_title(state, args.title))
    if note is None:
        raise ValueError(f"Note {args.title!r} does not exist.")
    return {"title": note.title, "content": note.content}


def _verify_read(
    state: SimulationState, args: NoteReadArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    try:
        note = state.notes.get(resolve_note_title(state, args.title))
    except ValueError:
        note = None
    ok = note is not None and observation.get("content") == note.content
    return ok, {"exists": note is not None}, "note content verified"


def _list(state: SimulationState, args: NoteListArgs) -> dict[str, Any]:
    del args
    return {"titles": sorted(state.notes)}


def _verify_list(
    state: SimulationState, args: NoteListArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    del args
    expected = sorted(state.notes)
    ok = observation.get("titles") == expected
    return ok, {"titles": expected}, "note list verified"


def _create_risk(args: dict[str, Any], state: SimulationState) -> PermissionLevel:
    return PermissionLevel.CONFIRM if args.get("title") in state.notes else PermissionLevel.ALLOW


def build_specs() -> list[ToolSpec]:
    return [
        ToolSpec(
            tool_id="note.create",
            name="Create note",
            description=(
                "Create a note with a title and content. Overwriting a note needs confirmation."
            ),
            category=ToolCategory.NOTES,
            risk=PermissionLevel.ALLOW,
            risk_rule=_create_risk,
            args_model=NoteCreateArgs,
            execute=_create,
            verify=_verify_create,
            verification="The note exists with the requested content.",
            output_fields=("title", "overwritten"),
        ),
        ToolSpec(
            tool_id="note.read",
            name="Read note",
            description=(
                "Read one specific note by title. Use when the user names a note to read "
                "(for 'read the note <name>', title is <name>); do not use note.list."
            ),
            category=ToolCategory.NOTES,
            risk=PermissionLevel.ALLOW,
            args_model=NoteReadArgs,
            execute=_read,
            verify=_verify_read,
            preconditions=("The note exists.",),
            verification="The returned content matches the stored note.",
            output_fields=("title", "content"),
        ),
        ToolSpec(
            tool_id="note.list",
            name="List notes",
            description="List all note titles. Use only when the user asks to list notes.",
            category=ToolCategory.NOTES,
            risk=PermissionLevel.ALLOW,
            args_model=NoteListArgs,
            execute=_list,
            verify=_verify_list,
            verification="The titles match the notes store.",
            output_fields=("titles",),
        ),
    ]
