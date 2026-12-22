from __future__ import annotations

import pytest

from sunday.brain.context import (
    MESSAGE_OVERHEAD_TOKENS,
    REPLY_PRIMING_TOKENS,
    build_context,
    estimate_messages_tokens,
    estimate_tokens,
)
from sunday.brain.providers.base import ChatMessage
from sunday.core.errors import ContextBudgetError


def test_token_estimate_is_conservative_for_ascii_and_hindi() -> None:
    assert estimate_tokens("") == 0
    assert estimate_tokens("hello") == 2  # ceil(5 / 3)
    assert estimate_tokens("भारत") == 8  # 4 non-ASCII chars * 2 tokens
    assert estimate_tokens("Hello भारत") == 2 + 8  # ceil(6/3) + 4*2
    messages = [ChatMessage(role="user", content="hi")]
    assert estimate_messages_tokens(messages) == REPLY_PRIMING_TOKENS + MESSAGE_OVERHEAD_TOKENS + 1


def test_oldest_complete_turn_pairs_dropped_first() -> None:
    history: list[ChatMessage] = []
    for i in range(10):
        history.append(ChatMessage(role="user", content=f"old question {i} " + "x" * 150))
        history.append(ChatMessage(role="assistant", content=f"old answer {i} " + "y" * 150))
    context = build_context(
        "Short system prompt.",
        history,
        "latest question",
        context_total_tokens=1024,
        output_reserve_tokens=300,
    )
    assert context[0].role == "system"
    assert context[-1].content == "latest question"
    assert estimate_messages_tokens(context) + 300 <= 1024
    kept = context[1:-1]
    assert len(kept) % 2 == 0
    # Oldest turns are gone; the newest kept turn is still present.
    assert kept[-1].content.startswith("old answer 9")
    assert all("old question 0 " not in m.content for m in kept)


def test_oversized_current_message_is_rejected_not_truncated() -> None:
    long_text = "word " * 3000
    with pytest.raises(ContextBudgetError, match="too long"):
        build_context(
            "Short system prompt.",
            [],
            long_text,
            context_total_tokens=4096,
            output_reserve_tokens=600,
        )


def test_hindi_current_message_budget() -> None:
    hindi = "भारत " * 100  # 500 non-ASCII chars -> 1000 estimated tokens
    context = build_context(
        "Short system prompt.",
        [],
        hindi,
        context_total_tokens=4096,
        output_reserve_tokens=600,
    )
    assert context[-1].content == hindi
    assert estimate_messages_tokens(context) + 600 <= 4096

    too_long_hindi = "भारत " * 700  # 3500 chars -> 7000 estimated tokens
    with pytest.raises(ContextBudgetError):
        build_context(
            "Short system prompt.",
            [],
            too_long_hindi,
            context_total_tokens=4096,
            output_reserve_tokens=600,
        )


def test_system_prompt_and_output_reserve_counted() -> None:
    with pytest.raises(ContextBudgetError):
        build_context(
            "S" * 3000,
            [],
            "hello",
            context_total_tokens=1024,
            output_reserve_tokens=600,
        )
