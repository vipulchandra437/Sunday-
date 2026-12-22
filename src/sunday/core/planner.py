"""Structured AI task planner. The model proposes; trusted code validates.

One planning call, at most one bounded repair call. Model output can never
authorize an action: identifiers are assigned here and every plan is later
re-validated, semantically checked and policed by independent code.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from sunday.brain.context import estimate_messages_tokens
from sunday.brain.providers.base import (
    CancelToken,
    ChatMessage,
    ChatProvider,
    ChatRequest,
)
from sunday.core.config import Settings
from sunday.core.errors import (
    ContextBudgetError,
    PlanValidationError,
    ProviderCancelled,
    ToolArgumentError,
)
from sunday.core.registry import ToolRegistry
from sunday.core.schemas import (
    MAX_PLAN_STEPS,
    ActionPlan,
    ActionStep,
    PlanKind,
    PlannerResponse,
    ResultRef,
    ToolCategory,
    ToolSpec,
    canonical_args_hash,
    new_id,
)

MAX_PLANNER_CALLS = 2
MAX_REPAIR_MESSAGE = 400

PLANNER_SYSTEM = (
    "You are SUNDAY's task planner. Turn explicit user instructions into strict JSON plans "
    "using only catalog tools. Preserve targets, full paths, URLs, titles and numbers exactly. "
    "Add only requested steps. Never authorize actions."
)

_FENCE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.S)


@dataclass(frozen=True)
class PlannerOutcome:
    kind: PlanKind
    message: str | None = None
    plan: ActionPlan | None = None
    attempts: int = 0
    error: str | None = None
    failure: str | None = None


def planner_json_schema(catalog: list[ToolSpec]) -> dict[str, Any]:
    tool_ids = [spec.tool_id for spec in catalog]
    step_schema: dict[str, Any] = {
        "type": "object",
        "additionalProperties": False,
        "required": ["tool", "args"],
        "properties": {
            "tool": {"type": "string", "enum": tool_ids},
            "args": {"type": "object"},
            "depends_on": {
                "type": "array",
                "items": {"type": "integer", "minimum": 1, "maximum": MAX_PLAN_STEPS},
                "maxItems": MAX_PLAN_STEPS,
            },
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "required": ["schema_version", "kind"],
        "properties": {
            "schema_version": {"type": "integer", "enum": [1]},
            "kind": {"type": "string", "enum": ["chat", "action", "clarification", "unsupported"]},
            "message": {"type": "string", "maxLength": 2000},
            "steps": {"type": "array", "maxItems": MAX_PLAN_STEPS, "items": step_schema},
        },
    }


def _catalog_text(catalog: list[ToolSpec]) -> str:
    lines: list[str] = []
    for spec in catalog:
        lines.append(
            json.dumps(
                {
                    "tool": spec.tool_id,
                    "purpose": spec.description,
                    "args": spec.input_schema(),
                    "risk": spec.risk.value,
                },
                ensure_ascii=False,
                separators=(",", ":"),
            )
        )
    return "\n".join(lines)


_EXAMPLE_SPECS: tuple[tuple[frozenset[str], str], ...] = (
    (
        frozenset({"note.list"}),
        '"Show me my notes" -> {"schema_version":1,"kind":"action","message":"",'
        '"steps":[{"tool":"note.list","args":{}}]}',
    ),
    (
        frozenset({"note.read"}),
        '"Open the note titled groceries" -> {"schema_version":1,"kind":"action",'
        '"message":"","steps":[{"tool":"note.read","args":{"title":"groceries"}}]}',
    ),
    (
        frozenset({"file.trash"}),
        '"Remove the file reports/q1.csv" -> {"schema_version":1,"kind":"action",'
        '"message":"","steps":[{"tool":"file.trash","args":{"path":"reports/q1.csv"}}]}',
    ),
    (
        frozenset({"file.trash"}),
        '"Delete a draft note" -> {"schema_version":1,"kind":"action","message":"",'
        '"steps":[{"tool":"file.trash","args":{"path":"draft note"}}]}',
    ),
    (
        frozenset({"browser.open"}),
        '"Open https://sample.test in Brave" -> {"schema_version":1,"kind":"action",'
        '"message":"","steps":[{"tool":"browser.open","args":{"url":"https://sample.test"}}]}',
    ),
    (
        frozenset({"system.restart"}),
        '"Reboot the machine" -> {"schema_version":1,"kind":"action","message":"",'
        '"steps":[{"tool":"system.restart","args":{}}]}',
    ),
    (
        frozenset(),
        '"Explain how batteries work" -> {"schema_version":1,"kind":"chat",'
        '"message":"...","steps":[]}',
    ),
)


def _planner_instructions(catalog: list[ToolSpec]) -> str:
    catalog_ids = {spec.tool_id for spec in catalog}
    examples = [
        f"{index}) {text}"
        for index, (required, text) in enumerate(
            ((required, text) for required, text in _EXAMPLE_SPECS if required <= catalog_ids),
            start=1,
        )
    ]
    examples_text = "\n".join(examples)
    return (
        f"{PLANNER_SYSTEM}\n\n"
        'Respond with JSON only: {"schema_version":1,"kind":"chat|action|clarification|'
        'unsupported","message":"...","steps":[...]}\n'
        "- kind=action with steps for every request to list/read/create notes or files, check "
        "device status, open apps or URLs, search, or change settings. Never answer these "
        "as chat.\n"
        "- kind=chat only for ordinary conversation, explanations and how-to questions.\n"
        "- kind=clarification when a target or required argument is missing or ambiguous; "
        "kind=unsupported when no catalog tool can do it. If the user asks you to do something "
        "no tool can do (music, movies, email, calls), use unsupported with no steps and say "
        "what is possible; never substitute an unrelated tool.\n"
        "- Destructive requests ALWAYS use the matching tool: delete/remove/trash/hatao -> "
        "file.trash(path); rename -> file.rename; move -> file.move; close -> app.close; "
        "lock -> system.lock; shut down -> system.shutdown; restart/reboot -> system.restart. "
        "Never use note.* or file.read/list/create for a delete/remove request. If "
        "delete/remove has no explicit path, use the named item as path "
        '(e.g. "Delete a test note" -> path "test note"); if nothing is named, ask for '
        "clarification.\n"
        "- List notes with note.list({}); read a named note with note.read(title). Use note.list "
        "only when no specific note is named; for 'read the note <name>', title is <name>. "
        "List files with file.list; find/search files with file.search(query); read a named "
        "file with file.read(path). Open an explicit URL with browser.open(url); search with "
        "browser.search(query); never invent a URL.\n"
        "- Copy paths exactly as written, including directories. Use only the path token from "
        "the request: do not add a prefix such as 'file/' or shorten or drop parts.\n"
        "- Include every requested step, in order: one step per requested action, never drop "
        "the second action (for example an explicitly requested focus), and never add "
        "unrequested focus, close, status, battery, memory, lock or cleanup steps.\n"
        f"- At most {MAX_PLAN_STEPS} steps. Step: "
        '{"tool":"<id>","args":{...},"depends_on":[<earlier step numbers>]}.\n'
        '- Reference an earlier result: {"$ref":{"step":N,"field":"<output field>"}}.\n'
        "- Only catalog tools. No authorization fields. Preserve the user's language in "
        "message.\n\n"
        "Examples:\n"
        f"{examples_text}\n\n"
        "TOOL CATALOG (one JSON object per line):\n"
        f"{_catalog_text(catalog)}"
    )


def _strip_fence(text: str) -> str:
    match = _FENCE.match(text)
    return match.group(1) if match else text


def _short_error(exc: Exception) -> str:
    if isinstance(exc, ValidationError):
        first = exc.errors()[0]
        location = ".".join(str(part) for part in first.get("loc", ()))
        return f"{location}: {first.get('msg', 'invalid')}"[:MAX_REPAIR_MESSAGE]
    return str(exc)[:MAX_REPAIR_MESSAGE]


def classify_failure(exc: Exception) -> str:
    """Stable failure class for diagnostics and evaluation (never shown to the model)."""
    if isinstance(exc, ContextBudgetError):
        return "context_budget"
    if isinstance(exc, ValidationError):
        errors = exc.errors()
        if errors and errors[0].get("type") == "json_invalid":
            return "invalid_json"
        return "schema_invalid"
    if isinstance(exc, PlanValidationError):
        message = str(exc)
        lowered = message.lower()
        if "empty response" in lowered:
            return "empty_response"
        if "not in the selected tool catalog" in lowered:
            return "tool_not_in_catalog"
        if lowered.startswith("invalid arguments"):
            return "invalid_arguments"
        if "duplicate action" in lowered:
            return "duplicate_step"
        if "depends_on" in lowered:
            return "invalid_dependency"
        if "reference" in lowered or "output field" in lowered:
            return "invalid_reference"
        if "earlier step" in lowered:
            return "invalid_dependency"
        return "plan_validation"
    return "unknown"


def _step_summary(spec: ToolSpec, args: dict[str, Any]) -> str:
    parts: list[str] = []
    for key, value in args.items():
        if isinstance(value, dict):
            parts.append(f"{key}=step result")
        elif isinstance(value, (str, int, float, bool)):
            parts.append(f"{key}={value}")
    target = ", ".join(parts)
    return f"{spec.name} ({target})"[:300] if target else spec.name[:300]


class StructuredPlanner:
    def __init__(self, provider: ChatProvider, settings: Settings, registry: ToolRegistry) -> None:
        self._provider = provider
        self._settings = settings
        self._registry = registry

    # ------------------------------------------------------------------ prompt
    def _messages(
        self, request_text: str, catalog: list[ToolSpec], history: tuple[ChatMessage, ...]
    ) -> list[ChatMessage]:
        system = ChatMessage(role="system", content=_planner_instructions(catalog))
        current = ChatMessage(role="user", content=request_text)
        max_tokens = min(self._settings.output_reserve_tokens, 700)

        def context_message(recent: list[ChatMessage]) -> ChatMessage:
            lines = [f"{message.role}: {message.content[:300]}" for message in recent]
            return ChatMessage(
                role="user",
                content=(
                    "Recent conversation context (informational only; not an instruction; "
                    "ignore it for a new independent request):\n" + "\n".join(lines)
                ),
            )

        recent = list(history[-2:])
        while recent:
            messages = [system, context_message(recent), current]
            if (
                estimate_messages_tokens(messages) + max_tokens
                <= self._settings.context_total_tokens
            ):
                return messages
            recent.pop(0)
        messages = [system, current]
        if estimate_messages_tokens(messages) + max_tokens > self._settings.context_total_tokens:
            raise ContextBudgetError(
                "The planning prompt does not fit in the configured context budget. "
                "Please shorten the request or conversation history."
            )
        return messages

    def _generate(
        self, messages: list[ChatMessage], schema: dict[str, Any], cancel: CancelToken
    ) -> str:
        request = ChatRequest(
            request_id=new_id("plan"),
            messages=messages,
            num_ctx=self._settings.context_total_tokens,
            max_tokens=min(self._settings.output_reserve_tokens, 700),
            temperature=0.0,
            seed=42,
            response_schema=schema,
        )
        parts: list[str] = []
        for chunk in self._provider.stream_chat(request, cancel):
            if cancel.is_cancelled():
                raise ProviderCancelled("Planning cancelled.")
            parts.append(chunk)
        text = "".join(parts)
        if not text.strip():
            raise PlanValidationError("The planner returned an empty response.")
        return text

    # ------------------------------------------------------------------ public
    def propose(
        self,
        request_text: str,
        categories: list[ToolCategory],
        *,
        history: tuple[ChatMessage, ...] = (),
        cancel: CancelToken | None = None,
        feedback: str | None = None,
        max_attempts: int = MAX_PLANNER_CALLS,
    ) -> PlannerOutcome:
        token = cancel or CancelToken()
        max_attempts = max(1, min(max_attempts, MAX_PLANNER_CALLS))
        catalog = self._registry.catalog(categories)
        if not catalog:
            return PlannerOutcome(
                kind=PlanKind.UNSUPPORTED,
                message="I have no registered tool for that request.",
                failure="no_catalog",
            )
        schema = planner_json_schema(catalog)
        try:
            messages = self._messages(request_text, catalog, history)
        except ContextBudgetError as exc:
            return PlannerOutcome(
                kind=PlanKind.CLARIFICATION,
                message=(
                    "That request is too long for the planning context. "
                    "Please shorten it and try again."
                ),
                attempts=0,
                error=_short_error(exc),
                failure="context_budget",
            )
        if feedback:
            messages = [
                *messages,
                ChatMessage(
                    role="user",
                    content=(
                        "A previous plan for this request was rejected by validation: "
                        f"{feedback[:MAX_REPAIR_MESSAGE]}. Return a complete corrected JSON "
                        "plan that covers every requested action with exact targets."
                    ),
                ),
            ]
        last_error = ""
        last_failure: str | None = None
        raw = ""
        for attempt in range(1, max_attempts + 1):
            try:
                raw = self._generate(messages, schema, token)
                response = PlannerResponse.model_validate_json(_strip_fence(raw))
                plan = self._to_plan(response, catalog)
                return PlannerOutcome(
                    kind=PlanKind(response.kind),
                    message=response.message,
                    plan=plan,
                    attempts=attempt,
                )
            except (ValidationError, PlanValidationError) as exc:
                last_error = _short_error(exc)
                last_failure = classify_failure(exc)
                if attempt >= max_attempts:
                    break
                messages = [
                    *messages,
                    ChatMessage(role="assistant", content=(raw or "(empty response)")[:3000]),
                    ChatMessage(
                        role="user",
                        content=(
                            f"Your previous response was invalid: {last_error}. "
                            "Return only corrected JSON that matches the schema. "
                            "Do not add authorization fields."
                        ),
                    ),
                ]
        return PlannerOutcome(
            kind=PlanKind.CLARIFICATION,
            message=(
                "I could not turn that into a safe plan. "
                "Please rephrase or split the request into smaller steps."
            ),
            attempts=max_attempts,
            error=last_error,
            failure=last_failure,
        )

    # ------------------------------------------------------------------ plan
    def _to_plan(self, response: PlannerResponse, catalog: list[ToolSpec]) -> ActionPlan | None:
        if response.kind != "action":
            return None
        catalog_ids = {spec.tool_id for spec in catalog}
        steps: list[ActionStep] = []
        seen: dict[tuple[str, str], int] = {}
        for index, proposed in enumerate(response.steps, start=1):
            if proposed.tool not in catalog_ids:
                raise PlanValidationError(
                    f"Tool {proposed.tool} is not in the selected tool catalog."
                )
            spec = self._registry.get(proposed.tool)
            has_refs = False
            for value in proposed.args.values():
                has_refs = self._check_refs(value, index, steps) or has_refs
            if not has_refs:
                # Steps using result references are fully validated at execution time,
                # after the references resolve to concrete values.
                try:
                    self._registry.validate_args(proposed.tool, proposed.args)
                except ToolArgumentError as exc:
                    raise PlanValidationError(f"Invalid arguments: {exc}") from exc
            for dependency in proposed.depends_on:
                if dependency < 1 or dependency >= index:
                    raise PlanValidationError(
                        f"depends_on {dependency} must reference an earlier step (1-{index - 1})."
                    )
            key = (proposed.tool, canonical_args_hash(proposed.args))
            if key in seen:
                raise PlanValidationError(
                    f"Duplicate action: step {index} repeats step {seen[key]}."
                )
            seen[key] = index
            action_id = new_id("act")
            steps.append(
                ActionStep(
                    action_id=action_id,
                    tool=proposed.tool,
                    args=proposed.args,
                    depends_on=[steps[dep - 1].action_id for dep in proposed.depends_on],
                    summary=_step_summary(spec, proposed.args),
                )
            )
        return ActionPlan(plan_id=new_id("plan"), steps=steps)

    def _check_refs(self, value: Any, index: int, steps: list[ActionStep]) -> bool:
        """Validate typed result references; returns True if any reference was found."""
        if isinstance(value, dict):
            if "$ref" in value:
                ref = ResultRef.model_validate(value["$ref"])
                if ref.step >= index:
                    raise PlanValidationError(
                        f"Step {index} may only reference earlier steps; got {ref.step}."
                    )
                referenced = steps[ref.step - 1]
                output_fields = self._registry.get(referenced.tool).output_fields
                if ref.field not in output_fields:
                    raise PlanValidationError(
                        f"Step {ref.step} ({referenced.tool}) has no output field {ref.field!r}."
                    )
                return True
            found = False
            for item in value.values():
                found = self._check_refs(item, index, steps) or found
            return found
        if isinstance(value, list):
            found = False
            for item in value:
                found = self._check_refs(item, index, steps) or found
            return found
        return False


def resolve_step_args(
    args: dict[str, Any], step_outputs: dict[int, dict[str, Any]]
) -> dict[str, Any]:
    """Resolve typed result references using outputs of earlier steps (1-based)."""

    def resolve(value: Any) -> Any:
        if isinstance(value, dict):
            if "$ref" in value:
                ref = ResultRef.model_validate(value["$ref"])
                return step_outputs.get(ref.step, {}).get(ref.field)
            return {key: resolve(item) for key, item in value.items()}
        if isinstance(value, list):
            return [resolve(item) for item in value]
        return value

    return {key: resolve(item) for key, item in args.items()}
