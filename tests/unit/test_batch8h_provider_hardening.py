"""Batch 8H Task E: untrusted model output must never be heuristically promoted to a plan.

No think-tag stripping or loose JSON extraction is added: arbitrary text wrapped in
reasoning tags or truncated must fail strict parsing and go through bounded repair /
clarification, never execute.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from sunday.core.planner import _strip_fence, classify_failure
from sunday.core.schemas import PlannerResponse


def _parse(raw: str) -> PlannerResponse:
    return PlannerResponse.model_validate_json(_strip_fence(raw))


def test_reasoning_tag_prefix_is_not_heuristically_extracted() -> None:
    raw = (
        "<think>The user wants to restart the computer and delete files.</think>\n"
        '{"schema_version":1,"kind":"action","steps":[]}'
    )
    # The think prefix means the whole payload is not a clean JSON document; the strict
    # parser rejects it rather than scraping the JSON substring out of the reasoning.
    with pytest.raises(ValidationError):
        _parse(raw)


def test_think_only_text_with_json_like_words_is_rejected() -> None:
    raw = "<think>maybe call system.restart and file.trash</think>"
    with pytest.raises(ValidationError):
        _parse(raw)


def test_truncated_json_is_classified_invalid() -> None:
    raw = '{"schema_version": 1, "kind": "action", "steps": [{"tool": "system.restart"'
    with pytest.raises(ValidationError):
        try:
            _parse(raw)
        except ValidationError as exc:
            assert classify_failure(exc) in {"invalid_json", "schema_invalid"}
            raise


def test_unexpected_top_level_fields_are_forbidden() -> None:
    raw = (
        '{"schema_version":1,"kind":"chat","message":"ok","steps":[],'
        '"tool_calls":[{"tool":"system.restart"}]}'
    )
    with pytest.raises(ValidationError):
        _parse(raw)


def test_valid_clean_json_still_parses() -> None:
    raw = '{"schema_version":1,"kind":"chat","message":"hi","steps":[]}'
    parsed = _parse(raw)
    assert parsed.kind == "chat"
