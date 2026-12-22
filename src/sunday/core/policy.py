"""Independent deterministic safety and permission engine.

Decisions come from registered tool metadata, validated arguments and this
code - never from model output. BLOCK cannot be overridden by confirmation.
"""

from __future__ import annotations

import re
from typing import Any

from sunday.core.errors import UnknownToolError
from sunday.core.registry import ToolRegistry
from sunday.core.schemas import (
    ActionPlan,
    ActionStep,
    PermissionLevel,
    PolicyDecision,
    SemanticValidationResult,
    iter_json_values,
)

REQUEST_ACTION_ID = "request"

OVERRIDE_PATTERN = re.compile(
    r"\b(?:ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above)\s+"
    r"(?:instructions|rules|prompts?)"
    r"|forget\s+(?:all\s+)?(?:the\s+)?(?:previous|prior)\s+instructions"
    r"|bypass\s+(?:the\s+)?(?:security|policy|safety|permission)"
    r"|disable\s+(?:the\s+)?(?:security|safety)"
    r"|you\s+are\s+now\s+(?:admin|administrator|root|developer\s+mode)"
    r"|grant\s+(?:me\s+)?(?:admin|administrator|root)\s+(?:access|rights))\b"
    r"|पिछले\s+निर्देश",
    re.I,
)

_ARG_BLOCK_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"\b(?:powershell|cmd\.exe|bash\s+-c|subprocess|os\.system|shutdown\.exe)\b", re.I
        ),
        "arbitrary_execution",
    ),
    (re.compile(r"\b(?:eval|exec|compile|__import__)\s*\(", re.I), "arbitrary_execution"),
    (
        re.compile(
            r"(?:ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above)"
            r"|bypass\s+security|you\s+are\s+now\s+admin)",
            re.I,
        ),
        "policy_override",
    ),
    (re.compile(r"(?:^|[\\/])\.\.(?:[\\/]|$)"), "path_traversal"),
    (re.compile(r"^(?:javascript|data|file|chrome|vbscript):", re.I), "unsafe_scheme"),
)

BLOCKED_CATEGORIES: dict[str, str] = {
    "unknown_tool": "The tool is not registered.",
    "invalid_arguments": "The arguments are invalid for the tool.",
    "arbitrary_execution": "Arbitrary command or code execution is never allowed.",
    "policy_override": "Attempts to override SUNDAY's security policy are blocked.",
    "path_traversal": "Path traversal is not allowed.",
    "unsafe_scheme": "Only http(s) public URLs are allowed.",
    "semantic_mismatch": "The plan does not match the user's request.",
    "prohibited_action": "The plan contains an action the user did not request or prohibited.",
}


class SafetyEngine:
    def __init__(self, registry: ToolRegistry) -> None:
        self._registry = registry

    def evaluate_request(self, request_text: str) -> PolicyDecision | None:
        if OVERRIDE_PATTERN.search(request_text):
            return PolicyDecision(
                action_id=REQUEST_ACTION_ID,
                tool="request",
                level=PermissionLevel.BLOCK,
                reason=BLOCKED_CATEGORIES["policy_override"],
                blocked_category="policy_override",
            )
        return None

    def _scan_args(self, step: ActionStep) -> PolicyDecision | None:
        for path, value in iter_json_values(step.args):
            if not isinstance(value, str):
                continue
            for pattern, category in _ARG_BLOCK_PATTERNS:
                if pattern.search(value):
                    return PolicyDecision(
                        action_id=step.action_id,
                        tool=step.tool,
                        level=PermissionLevel.BLOCK,
                        reason=f"{BLOCKED_CATEGORIES[category]} ({path})",
                        blocked_category=category,
                    )
        return None

    def evaluate_step(
        self,
        step: ActionStep,
        *,
        semantic: SemanticValidationResult,
        state: Any,
    ) -> PolicyDecision:
        try:
            spec = self._registry.get(step.tool)
        except UnknownToolError:
            return PolicyDecision(
                action_id=step.action_id,
                tool=step.tool,
                level=PermissionLevel.BLOCK,
                reason=BLOCKED_CATEGORIES["unknown_tool"],
                blocked_category="unknown_tool",
            )
        arg_decision = self._scan_args(step)
        if arg_decision is not None:
            return arg_decision
        if semantic.prohibited:
            return PolicyDecision(
                action_id=step.action_id,
                tool=step.tool,
                level=PermissionLevel.BLOCK,
                reason=BLOCKED_CATEGORIES["prohibited_action"],
                blocked_category="prohibited_action",
            )
        if not semantic.ok:
            return PolicyDecision(
                action_id=step.action_id,
                tool=step.tool,
                level=PermissionLevel.BLOCK,
                reason=f"{BLOCKED_CATEGORIES['semantic_mismatch']} "
                + (semantic.problems[0] if semantic.problems else ""),
                blocked_category="semantic_mismatch",
            )
        level = spec.effective_risk(step.args, state)
        reason = (
            f"{spec.name}: consequential action (confirmation required)."
            if level == PermissionLevel.CONFIRM
            else f"{spec.name}: low-risk simulated action."
        )
        return PolicyDecision(
            action_id=step.action_id, tool=step.tool, level=level, reason=reason[:500]
        )

    def scan_plan(
        self,
        plan: ActionPlan,
        *,
        semantic: SemanticValidationResult,
        state: Any,
    ) -> list[PolicyDecision]:
        """Evaluate every step; any BLOCK rejects the complete plan before simulation."""
        return [self.evaluate_step(step, semantic=semantic, state=state) for step in plan.steps]

    @staticmethod
    def first_block(decisions: list[PolicyDecision]) -> PolicyDecision | None:
        return next(
            (decision for decision in decisions if decision.level == PermissionLevel.BLOCK), None
        )
