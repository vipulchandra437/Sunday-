"""Conservative token budgeting without an exact tokenizer.

Estimate: ASCII text ~3 chars/token, non-ASCII characters 2 tokens each
(Devanagari is 3 UTF-8 bytes and often splits into multiple byte-level tokens),
plus per-message chat-template overhead. Deliberately conservative with margin.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from sunday.brain.providers.base import ChatMessage
from sunday.core.errors import ContextBudgetError

MESSAGE_OVERHEAD_TOKENS = 8
REPLY_PRIMING_TOKENS = 16


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    ascii_chars = sum(1 for ch in text if ord(ch) < 128)
    non_ascii_chars = len(text) - ascii_chars
    return math.ceil(ascii_chars / 3) + non_ascii_chars * 2


def estimate_messages_tokens(messages: Sequence[ChatMessage]) -> int:
    total = REPLY_PRIMING_TOKENS
    for message in messages:
        total += MESSAGE_OVERHEAD_TOKENS + estimate_tokens(message.content)
    return total


def build_context(
    system_prompt: str,
    history: Sequence[ChatMessage],
    user_text: str,
    *,
    context_total_tokens: int,
    output_reserve_tokens: int,
) -> list[ChatMessage]:
    """Build system + trimmed complete history + current user message.

    Drops oldest complete turn pairs first. Never truncates the current message:
    if it cannot fit, raises ContextBudgetError with an explicit user warning.
    """
    system = ChatMessage(role="system", content=system_prompt)
    current = ChatMessage(role="user", content=user_text)

    base = [system, current]
    if estimate_messages_tokens(base) + output_reserve_tokens > context_total_tokens:
        raise ContextBudgetError(
            f"Your message is too long for the {context_total_tokens}-token context budget. "
            "Please shorten it and try again."
        )

    trimmed = list(history)
    while trimmed:
        candidate = [system, *trimmed, current]
        if estimate_messages_tokens(candidate) + output_reserve_tokens <= context_total_tokens:
            return candidate
        drop = min(2, len(trimmed))
        trimmed = trimmed[drop:]
    return base
