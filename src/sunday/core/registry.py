"""One authoritative typed tool registry with capability catalog selection."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from pydantic import BaseModel, ValidationError

from sunday.core.errors import DuplicateToolError, ToolArgumentError, UnknownToolError
from sunday.core.schemas import ToolCategory, ToolSpec
from sunday.tools import mock_apps, mock_browser, mock_files, mock_notes, mock_system


class ToolRegistry:
    def __init__(self, specs: Iterable[ToolSpec] = ()) -> None:
        self._tools: dict[str, ToolSpec] = {}
        for spec in specs:
            self.register(spec)

    def register(self, spec: ToolSpec) -> None:
        if not spec.tool_id or not spec.name or not spec.description:
            raise DuplicateToolError("Tool id, name and description are required.")
        if spec.tool_id in self._tools:
            raise DuplicateToolError(f"Tool {spec.tool_id} is already registered.")
        if not issubclass(spec.args_model, BaseModel):
            raise DuplicateToolError(f"Tool {spec.tool_id} has no Pydantic argument model.")
        if spec.timeout_seconds <= 0:
            raise DuplicateToolError(f"Tool {spec.tool_id} needs a positive timeout.")
        if not spec.simulation:
            raise DuplicateToolError("Phase 2 registers simulated tools only.")
        self._tools[spec.tool_id] = spec

    def get(self, tool_id: str) -> ToolSpec:
        try:
            return self._tools[tool_id]
        except KeyError:
            raise UnknownToolError(f"Unknown tool {tool_id!r}.") from None

    def __contains__(self, tool_id: object) -> bool:
        return tool_id in self._tools

    def __len__(self) -> int:
        return len(self._tools)

    def tool_ids(self) -> list[str]:
        return sorted(self._tools)

    def specs(self) -> list[ToolSpec]:
        return [self._tools[tool_id] for tool_id in sorted(self._tools)]

    def catalog(self, categories: Sequence[ToolCategory]) -> list[ToolSpec]:
        """Adaptive catalog: only the selected categories, in stable order."""
        wanted = set(categories)
        return [spec for tool_id, spec in sorted(self._tools.items()) if spec.category in wanted]

    def validate_args(self, tool_id: str, args: dict[str, object]) -> BaseModel:
        spec = self.get(tool_id)
        if not isinstance(args, dict):
            raise ToolArgumentError(f"{tool_id}: arguments must be an object.")
        try:
            return spec.args_model.model_validate(args)
        except ValidationError as exc:
            first = exc.errors()[0]
            location = ".".join(str(part) for part in first.get("loc", ())) or "args"
            reason = str(first.get("msg", "invalid value"))
            raise ToolArgumentError(f"{tool_id}: {location}: {reason}") from exc


def build_default_registry() -> ToolRegistry:
    specs: list[ToolSpec] = []
    for module in (mock_apps, mock_system, mock_browser, mock_files, mock_notes):
        specs.extend(module.build_specs())
    return ToolRegistry(specs)
